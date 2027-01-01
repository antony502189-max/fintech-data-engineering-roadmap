"""Refresh the embedded SQLite evidence in the single-file browser lab."""
from contextlib import closing
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fintech_lab.contracts import parse_time
from fintech_lab.investigate import CUTOFF, read_statement, snapshot
from fintech_lab.synthetic import payments, settlement
from fintech_lab.warehouse import connect, ingest

HTML = ROOT / "labs" / "replay.html"
MARKER = '<script id="evidence" type="application/json">'


def evidence():
    events = payments()
    before = [e for e in events if parse_time(e["received_at"]) < parse_time(CUTOFF)]
    later = [e for e in events if e not in before]
    revised = read_statement(ROOT / "labs" / "processor_update.csv")
    stages = []
    with closing(connect()) as db:
        for batch, statement in ((before, settlement()), (later, settlement()),
                                 (events, settlement()), ([], revised)):
            changes = ingest(db, batch)
            ids = [row[0] for row in db.execute("SELECT event_id FROM raw_events ORDER BY event_id")]
            postings = db.execute("SELECT COUNT(*) FROM ledger_entries").fetchone()[0]
            stages.append({**snapshot(db, statement), "changes": changes, "ids": ids, "postings": postings})
    return {"events": events, "stages": stages}


def refreshed(html):
    head, marker, tail = html.partition(MARKER)
    _, end, rest = tail.partition("</script>")
    if not marker or not end or MARKER in rest:
        raise ValueError("Expected one embedded evidence block")
    data = json.dumps(evidence(), ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    return f"{head}{marker}\n{data}\n{end}{rest}"


if __name__ == "__main__":
    HTML.write_text(refreshed(HTML.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print("Refreshed four SQLite snapshots in labs/replay.html")
