"""Keep the offline handout in lockstep with the same live SQLite lab as the CLI."""
import json
import unittest

from fintech_lab.investigate import investigate
from fintech_lab.synthetic import settlement
from scripts.sync_replay import HTML, MARKER, refreshed


class BrowserLabTests(unittest.TestCase):
    def setUp(self):
        self.html = HTML.read_text(encoding="utf-8")
        self.data = json.loads(self.html.split(MARKER)[1].split("</script>")[0])

    def test_committed_evidence_is_current(self):
        self.assertEqual(self.html, refreshed(self.html), "Run python scripts/sync_replay.py")

    def test_first_two_snapshots_agree_with_the_cli(self):
        report = investigate(settlement())
        for step, key in enumerate(("before", "after")):
            for field in ("daily", "reconciliation"):
                self.assertEqual(self.data["stages"][step][field], report[key][field])

    def test_display_units_and_four_questions_have_the_expected_evidence(self):
        first, late, replay, revised = self.data["stages"]
        self.assertEqual({e["currency"] for e in self.data["events"]}, {"USD", "EUR"})
        self.assertEqual([s["postings"] for s in (first, late, replay, revised)], [10, 12, 12, 12])
        self.assertEqual(replay["changes"], {"inserted": 0, "duplicates": 6, "quarantined": 0})
        self.assertEqual(late["reconciliation"], replay["reconciliation"])
        self.assertEqual([s["reconciliation"][2]["delta_minor"] for s in (first, late, replay, revised)],
                         [None, -100, -100, 0])
        self.assertEqual([r["payment_id"] for r in revised["reconciliation"] if r["status"] != "matched"],
                         ["p9"])
