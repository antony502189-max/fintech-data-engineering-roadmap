"""Run all reference queries or grade one personal SQLite query."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fintech_lab.synthetic import event, payments, settlement
from fintech_lab.warehouse import connect, ingest

SOLUTIONS = ROOT / "sql" / "solutions"


def check_rows(db, query, expected, label, **params):
    actual = [tuple(row) for row in db.execute(query, params)]
    if actual != expected or any(isinstance(v, float) for row in actual for v in row):
        raise ValueError(f"{label} expected {expected!r}, got {actual!r}")
    print(f"PASS {label}")


def check_journal(path):
    query = path.read_text(encoding="utf-8-sig")
    with closing(connect()) as db:
        ingest(db, payments())
        check_rows(db, query, [], "balanced journal")
        db.execute("""UPDATE ledger_entries SET signed_minor=signed_minor+1
                      WHERE event_id='e1' AND account='processor_receivable'""")
        check_rows(db, query, [("e1", "USD")], "imbalance")
        db.rollback()
        db.execute("DELETE FROM ledger_entries WHERE event_id='e2'")
        check_rows(db, query, [("e2", "USD")], "entirely missing journal")
        db.rollback()
        db.execute("UPDATE ledger_entries SET currency='EUR' WHERE event_id='e1'")
        check_rows(db, query, [("e1", "USD")], "balanced pair in the wrong currency")
        db.rollback()
        db.execute("INSERT INTO ledger_entries VALUES ('e2', 'a', 'EUR', 10), ('e2', 'b', 'EUR', -10)")
        db.execute("DELETE FROM ledger_entries WHERE event_id='e4' AND signed_minor<0")
        check_rows(db, query, [("e2", "USD"), ("e4", "EUR")], "extra pair and incomplete pair")


def check_late_cash(path):
    query = path.read_text(encoding="utf-8-sig")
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


def check_reconciliation(path):
    query = path.read_text(encoding="utf-8-sig")

    def scenario(label, events, statement, expected):
        with closing(connect()) as db:
            ingest(db, events)
            db.execute("""CREATE TABLE statement(
                payment_id TEXT NOT NULL, currency TEXT NOT NULL, net_minor INTEGER NOT NULL,
                PRIMARY KEY (payment_id, currency))""")
            db.executemany("INSERT INTO statement VALUES (?, ?, ?)", statement)
            check_rows(db, query, expected, label)

    original = [(r["payment_id"], r["currency"], r["net_minor"]) for r in settlement()]
    scenario("shop and processor", payments(), original, [
        ("p1", "USD", 7700, 7700, 0, "matched"),
        ("p2", "EUR", 4900, 4900, 0, "matched"),
        ("p3", "USD", 2500, 2400, -100, "amount_mismatch"),
        ("p9", "USD", None, 500, None, "unexpected_external"),
    ])
    scenario("zero, absent and cross-currency keys", [
        event("a", "p1", "captured", 100), event("b", "p1", "refunded", 100),
        event("c", "p2", "captured", 300, "EUR"),
        event("d", "p2", "captured", 300),
    ], [("p2", "USD", 0), ("p1", "JPY", 0), ("p1", "USD", 0)], [
        ("p1", "JPY", None, 0, None, "unexpected_external"),
        ("p1", "USD", 0, 0, 0, "matched"),
        ("p2", "EUR", 300, None, None, "missing_external"),
        ("p2", "USD", 300, 0, -300, "amount_mismatch"),
    ])
    scenario("equal captures and offsetting differences", [
        event("a", "p2", "captured", 250), event("b", "p2", "captured", 250),
        event("c", "p1", "refunded", 80), event("d", "p2", "fee", 20),
    ], [("p1", "USD", -70), ("p2", "USD", 470)], [
        ("p1", "USD", -80, -70, 10, "amount_mismatch"),
        ("p2", "USD", 480, 470, -10, "amount_mismatch"),
    ])
    scenario("empty shop", [], [("p4", "KWD", -25)], [
        ("p4", "KWD", None, -25, None, "unexpected_external"),
    ])
    scenario("empty statement", [event("a", "p4", "fee", 60)], [], [
        ("p4", "USD", -60, None, None, "missing_external"),
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--journal", type=Path, help="Check a copy of 05-ledger.sql")
    group.add_argument("--late-cash", type=Path, help="Check a copy of 06-late-cash.sql")
    group.add_argument("--reconcile", type=Path, help="Check a copy of 07-reconcile.sql")
    args = parser.parse_args()
    checks = [
        (args.journal, check_journal, "05-ledger.sql"),
        (args.late_cash, check_late_cash, "06-late-cash.sql"),
        (args.reconcile, check_reconciliation, "07-reconcile.sql"),
    ]
    references = not any(path for path, _, _ in checks)
    try:
        for path, check, filename in checks:
            if references or path:
                check(path or SOLUTIONS / filename)
    except (OSError, sqlite3.Error, ValueError) as exc:
        sys.exit(f"SQL check failed | {exc}")


if __name__ == "__main__":
    main()
