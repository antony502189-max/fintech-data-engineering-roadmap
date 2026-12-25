"""Follow a late payment through two snapshots of the synthetic warehouse."""
import argparse
import csv
from collections import Counter
from contextlib import closing
from pathlib import Path
import re

from .contracts import parse_time
from .money import EXPONENTS
from .quickstart import print_reconciliation
from .reconcile import reconcile
from .synthetic import event, payments, settlement
from .warehouse import assert_balanced, connect, daily, ingest

CUTOFF = "2026-01-03T00:00:00Z"


def read_statement(path):
    """Read the lab's CSV format. A blank amount cannot confirm zero."""
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["payment_id", "currency", "net_minor"]:
            raise ValueError("Expected CSV header payment_id,currency,net_minor")
        for fields in reader:
            if len(fields) != 3:
                raise ValueError(f"Line {reader.line_num} needs three fields")
            payment, currency, amount = fields
            if not re.fullmatch(r"p[0-9]+", payment) or currency not in EXPONENTS:
                raise ValueError(f"Line {reader.line_num} needs a lab ID like p3 and a supported currency")
            if not re.fullmatch(r"-?[0-9]+", amount):
                raise ValueError(f"Line {reader.line_num} needs integer minor units")
            rows.append({"payment_id": payment, "currency": currency, "net_minor": int(amount)})
    return rows


def snapshot(db, statement):
    """Save query results now. The daily view will change on the next load."""
    assert_balanced(db)
    return {"daily": daily(db), "reconciliation": reconcile(db, statement)}


def investigate(statement):
    """Compare two states of internal data against the same independent statement."""
    events = payments()
    cutoff = parse_time(CUTOFF)
    early, late = [], []
    for row in events:
        if parse_time(row["received_at"]) < cutoff:
            early.append(row)
        else:
            late.append(row)

    # Send one invalid control row only once. Its amount is text.
    invalid = event("bad", "p0", "captured", "900")
    with closing(connect()) as db:
        first = ingest(db, [*early, invalid])
        before = snapshot(db, statement)
        arrival = ingest(db, late)
        replay = ingest(db, events)
        after = snapshot(db, statement)
        reasons = [row["reason"] for row in db.execute("SELECT reason FROM quarantine")]
        postings = db.execute("SELECT COUNT(*) FROM ledger_entries").fetchone()[0]
    return {"first": first, "before": before, "arrival": arrival, "replay": replay,
            "after": after, "reasons": reasons, "postings": postings}


def alert_preview(report):
    """Build a counts-only message locally. There is no transport or account."""
    issues = Counter(row["status"] for row in report["after"]["reconciliation"]
                     if row["status"] != "matched")
    details = ", ".join(f"{key}={issues[key]}" for key in sorted(issues))
    return (f"Synthetic lab | quarantined={len(report['reasons'])} | "
            f"{details or 'no settlement exceptions'}")


def print_report(report):
    print("SYNTHETIC PAYMENTS | amounts in minor units")
    print(f"Before {CUTOFF} | {report['first']['inserted']} accepted, "
          f"{report['first']['quarantined']} quarantined")
    for reason in report["reasons"]:
        print(f"  Rejected control row: {reason}")
    print(f"Later delivery | {report['arrival']['inserted']} accepted")
    print(f"Replay of valid events | {report['replay']['inserted']} inserted, "
          f"{report['replay']['duplicates']} duplicates")
    print(f"Journal | {report['postings']} postings, balanced")

    print("\nCash by event day (UTC) | before -> after late delivery")
    previous_cash = {(r["event_date"], r["currency"]): r["net_minor"]
                     for r in report["before"]["daily"]}
    for row in report["after"]["daily"]:
        key = row["event_date"], row["currency"]
        print(f"{key[0]} {key[1]}  {previous_cash.get(key, 'n/a')} -> {row['net_minor']}")

    print("\nSame statement, different internal evidence")
    previous_status = {(r["payment_id"], r["currency"]): r["status"]
                       for r in report["before"]["reconciliation"]}
    for row in report["after"]["reconciliation"]:
        key = row["payment_id"], row["currency"]
        old = previous_status.get(key, "absent")
        if old != row["status"]:
            print(f"{key[0]} {key[1]}  {old} -> {row['status']}")

    print("\nSettlement after delivery | delta = external - expected")
    print_reconciliation(report["after"]["reconciliation"])
    print("\nTry labs/INVESTIGATION.md for answers and SQL practice.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--statement", type=Path, help="Local synthetic CSV to replace the example statement")
    parser.add_argument("--telegram-preview", action="store_true", help="Print an offline alert. Nothing is sent.")
    args = parser.parse_args()
    try:
        statement = read_statement(args.statement) if args.statement else settlement()
        report = investigate(statement)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print_report(report)
    if args.telegram_preview:
        print("\nTelegram preview (offline)")
        print(alert_preview(report))


if __name__ == "__main__":
    main()
