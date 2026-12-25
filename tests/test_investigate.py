"""Check both command-line paths and the evidence behind the learner's answers."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fintech_lab.investigate import alert_preview, investigate, read_statement
from fintech_lab.synthetic import settlement

ROOT = Path(__file__).resolve().parents[1]
UPDATE = "labs/processor_update.csv"


class InvestigationTests(unittest.TestCase):
    def run_lab(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "fintech_lab.investigate", *args],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_control_and_replay_do_not_create_cash(self):
        report = investigate(settlement())
        self.assertEqual(report["first"], {"inserted": 5, "duplicates": 0, "quarantined": 1})
        self.assertEqual(report["arrival"], {"inserted": 1, "duplicates": 0, "quarantined": 0})
        self.assertEqual(report["replay"], {"inserted": 0, "duplicates": 6, "quarantined": 0})
        self.assertEqual(len(report["reasons"]), 1)
        self.assertIn("amount_minor", report["reasons"][0])
        self.assertEqual(report["postings"], 12)
        self.assertEqual(alert_preview(report),
                         "Synthetic lab | quarantined=1 | amount_mismatch=1, unexpected_external=1")

    def test_only_the_original_usd_day_changes(self):
        report = investigate(settlement())
        for stage, expected, count in (("before", 9700, 2), ("after", 12200, 3)):
            cash = {(r["event_date"], r["currency"]): (r["net_minor"], r["event_count"])
                    for r in report[stage]["daily"]}
            self.assertEqual(cash, {
                ("2026-01-01", "USD"): (expected, count),
                ("2026-01-01", "EUR"): (4900, 2),
                ("2026-01-02", "USD"): (-2000, 1),
            })

    def test_first_run_and_updated_csv_at_the_documented_entry_point(self):
        first = self.run_lab()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("2026-01-01 USD  9700 -> 12200", first.stdout)
        self.assertIn("p3 USD  unexpected_external -> amount_mismatch", first.stdout)
        self.assertRegex(first.stdout, r"p3\s+USD\s+2500\s+2400\s+-100\s+amount_mismatch")
        self.assertNotIn("Telegram", first.stdout)

        updated = self.run_lab("--statement", UPDATE, "--telegram-preview")
        self.assertEqual(updated.returncode, 0, updated.stderr)
        self.assertIn("p3 USD  unexpected_external -> matched", updated.stdout)
        self.assertRegex(updated.stdout, r"p3\s+USD\s+2500\s+2500\s+0\s+matched")
        self.assertRegex(updated.stdout, r"p9\s+USD\s+n/a\s+500\s+n/a\s+unexpected_external")
        self.assertIn("Telegram preview (offline)", updated.stdout)
        self.assertEqual(updated.stdout.splitlines()[-1],
                         "Synthetic lab | quarantined=1 | unexpected_external=1")

    def test_statement_update_changes_only_p3_and_leaves_the_original_intact(self):
        original = settlement()
        revised = read_statement(ROOT / UPDATE)
        self.assertEqual(revised, [dict(r, net_minor=2500) if r["payment_id"] == "p3" else r
                                   for r in original])
        self.assertEqual(investigate(original)["after"]["daily"], investigate(revised)["after"]["daily"])
        self.assertEqual(original, settlement())

    def test_zero_and_missing_are_distinct(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "statement.csv"
            path.write_text("payment_id,currency,net_minor\np1,USD,0\np2,EUR,-10\n", encoding="utf-8")
            report = investigate(read_statement(path))
        rows = {r["payment_id"]: r for r in report["after"]["reconciliation"]}
        self.assertEqual(rows["p1"]["delta_minor"], -7700)
        self.assertEqual(rows["p2"]["delta_minor"], -4910)
        self.assertEqual(rows["p3"]["status"], "missing_external")
        self.assertIsNone(rows["p3"]["delta_minor"])

    def test_late_cash_grader_rejects_starter_and_wrong_boundary(self):
        def grade(path):
            return subprocess.run(
                [sys.executable, "scripts/check_sql.py", "--late-cash", str(path)],
                cwd=ROOT, capture_output=True, text=True,
            )

        starter = grade(ROOT / "sql/exercises/06-late-cash.sql")
        self.assertEqual(starter.returncode, 1)
        self.assertIn("late capture", starter.stderr)
        reference = ROOT / "sql/solutions/06-late-cash.sql"
        self.assertEqual(grade(reference).returncode, 0)
        with tempfile.TemporaryDirectory() as directory:
            wrong = Path(directory) / "wrong.sql"
            query = reference.read_text(encoding="utf-8")
            wrong.write_text(query.replace(">= :cutoff", "> :cutoff"), encoding="utf-8")
            result = grade(wrong)
        self.assertEqual(result.returncode, 1)
        self.assertIn("cutoff boundaries", result.stderr)

    def test_invalid_statements_fail_before_printing_a_report_or_alert(self):
        header = "payment_id,currency,net_minor\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            for data, reason in [
                ("payment_id,amount\n", "header"),
                (header + "p3,USD\n", "three fields"),
                (header + "p3,USD,25.00\n", "integer minor units"),
                (header + "p3,USD,\n", "integer minor units"),
                (header + "p3,XYZ,25\n", "supported currency"),
                (header + "p3,USD,25\np3,USD,25\n", "Duplicate settlement key"),
            ]:
                with self.subTest(data=data):
                    path.write_text(data, encoding="utf-8")
                    result = self.run_lab("--statement", str(path), "--telegram-preview")
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(reason, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
