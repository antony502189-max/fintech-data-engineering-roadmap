"""Verify the SQLite lab queries or check a learner's late-cash query."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fintech_lab.synthetic import event, payments
from fintech_lab.warehouse import connect, ingest

SOLUTIONS = ROOT / "sql" / "solutions"


def check_rows(db, query, expected, label, **params):
    actual = [tuple(row) for row in db.execute(query, params)]
    if actual != expected or any(isinstance(v, float) for row in actual for v in row):
        raise ValueError(f"{label} expected {expected!r}, got {actual!r}")
    print(f"PASS {label}")


def check_journal():
    query = (SOLUTIONS / "05-ledger.sql").read_text(encoding="utf-8")
    with closing(connect()) as db:
        ingest(db, payments())
        check_rows(db, query, [], "balanced journal")
        db.execute("""UPDATE ledger_entries SET signed_minor=signed_minor+1
                      WHERE event_id='e1' AND account='processor_receivable'""")
        check_rows(db, query, [("e1", "USD")], "imbalance")
        db.rollback()
        db.execute("DELETE FROM ledger_entries WHERE event_id='e2'")
        check_rows(db, query, [("e2", "USD")], "entirely missing journal")


def check_late_cash(path):
    query = path.read_text(encoding="utf-8")
    with closing(connect()) as db:
        ingest(db, payments())
        check_rows(db, query, [("2026-01-01", "USD", 2500)], "late capture",
                   cutoff="2026-01-03T00:00:00+00:00")
        check_rows(db, query, [], "all deliveries already received",
                   cutoff="2026-01-04T00:00:00+00:00")

    cutoff = "2026-01-02T12:00:00+00:00"
    with closing(connect()) as db:
        ingest(db, [
            event("a", "p1", "captured", 800, arrival=cutoff),
            event("b", "p1", "fee", 30, arrival=cutoff),
            event("c", "p2", "refunded", 200, "EUR", arrival=cutoff),
            event("d", "p3", "captured", 900, day="2026-01-02", arrival=cutoff),
            event("e", "p4", "captured", 60, day="2025-12-31", arrival=cutoff),
        ])
        expected = [("2025-12-31", "USD", 60), ("2026-01-01", "EUR", -200),
                    ("2026-01-01", "USD", 770)]
        check_rows(db, query, expected, "cutoff boundaries, signs and currencies", cutoff=cutoff)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--late-cash", type=Path, help="Check a local copy of 06-late-cash.sql")
    args = parser.parse_args()
    try:
        if args.late_cash is None:
            check_journal()
        check_late_cash(args.late_cash or SOLUTIONS / "06-late-cash.sql")
    except (OSError, sqlite3.Error, ValueError) as exc:
        sys.exit(f"SQL check failed | {exc}")


if __name__ == "__main__":
    main()
