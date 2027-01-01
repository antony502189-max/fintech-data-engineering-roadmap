"""Run personal queries through the same command students use."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SQLTests(unittest.TestCase):
    def grade(self, flag, path):
        return subprocess.run(
            [sys.executable, "scripts/check_sql.py", flag, str(path)],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_journal_and_statement_personal_queries(self):
        for flag, name in (("--journal", "05-ledger.sql"), ("--reconcile", "07-reconcile.sql")):
            with self.subTest(name=name):
                starter = self.grade(flag, ROOT / "sql/exercises" / name)
                self.assertEqual(starter.returncode, 1)
                self.assertIn("SQL check failed", starter.stderr)
                result = self.grade(flag, ROOT / "sql/solutions" / name)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.count("PASS "), 5)
                self.assertNotIn("late capture", result.stdout)

    def test_balanced_pairs_can_still_use_the_wrong_currency(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "incomplete.sql"
            path.write_text("""
                SELECT r.event_id, r.currency FROM raw_events r
                LEFT JOIN ledger_entries l USING(event_id)
                GROUP BY r.event_id, r.currency
                HAVING count(l.account)<>2 OR sum(l.signed_minor)<>0
                ORDER BY r.event_id, r.currency
            """, encoding="utf-8")
            result = self.grade("--journal", path)
            self.assertEqual(result.returncode, 1)
            self.assertIn("wrong currency", result.stderr)

    def test_reconciliation_rejects_lossy_queries(self):
        reference = (ROOT / "sql/solutions/07-reconcile.sql").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.sql"
            for old, new, case in (
                ("LEFT JOIN expected", "JOIN expected", "shop and processor"),
                ("s.net_minor AS actual_minor", "coalesce(s.net_minor,0) AS actual_minor", "zero, absent"),
                ("SUM(CASE", "SUM(DISTINCT CASE", "equal captures"),
            ):
                with self.subTest(change=new):
                    path.write_text(reference.replace(old, new), encoding="utf-8")
                    result = self.grade("--reconcile", path)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(case, result.stderr)
