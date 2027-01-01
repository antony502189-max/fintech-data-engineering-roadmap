"""Conservation must hold for the event's currency, even after corruption."""
from contextlib import closing
import unittest

from fintech_lab.synthetic import payments
from fintech_lab.warehouse import assert_balanced, assert_journal, connect, ingest


class JournalTests(unittest.TestCase):
    def test_bad_currency_and_extra_balanced_pair(self):
        for change in (
            "UPDATE ledger_entries SET currency='EUR' WHERE event_id='e1'",
            "UPDATE ledger_entries SET currency='JPY' WHERE event_id='e1' AND signed_minor>0",
            """INSERT INTO ledger_entries VALUES
               ('e1', 'extra_1', 'EUR', 100), ('e1', 'extra_2', 'EUR', -100)""",
        ):
            with self.subTest(change=change), closing(connect()) as db:
                ingest(db, payments())
                db.execute(change)
                with self.assertRaisesRegex(AssertionError, r"e1 \(USD\)"):
                    assert_balanced(db)
                db.rollback()
                assert_balanced(db)

    def test_balanced_does_not_certify_the_posted_amount(self):
        with closing(connect()) as db:
            ingest(db, payments())
            db.execute("UPDATE ledger_entries SET signed_minor=signed_minor*2 WHERE event_id='e1'")
            assert_balanced(db)
            posted = db.execute("SELECT max(signed_minor) FROM ledger_entries WHERE event_id='e1'")
            self.assertNotEqual(posted.fetchone()[0], payments()[0]['amount_minor'])

    def test_unrepresentable_utc_instant_quarantines_only_one_row(self):
        with closing(connect()) as db:
            bad = dict(payments()[0], event_time="0001-01-01T00:00:00+01:00")
            self.assertEqual(ingest(db, [payments()[1], bad]), {
                "duplicates": 0, "inserted": 1, "quarantined": 1,
            })
            assert_balanced(db)

    def test_journal_compares_balanced_postings_to_the_source(self):
        for event_id, edit in (
            ("e1", "SET signed_minor=signed_minor*2"),
            ("e2", "SET signed_minor=-signed_minor"),
            ("e3", "SET account='unknown'"),
        ):
            with self.subTest(event_id=event_id), closing(connect()) as db:
                ingest(db, payments())
                assert_journal(db)
                where = "WHERE event_id=?"
                if event_id == "e3":
                    where += " AND account='merchant_payable'"
                db.execute(f"UPDATE ledger_entries {edit} {where}", (event_id,))
                assert_balanced(db)
                with self.assertRaisesRegex(AssertionError, f"differs from event {event_id}"):
                    assert_journal(db)
