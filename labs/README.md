# Runnable payments lab

## Follow a payment in your browser

Open [replay.html](replay.html) on GitHub and choose **Download raw file**. Open the saved file in a browser with JavaScript enabled. If you already downloaded the repository, open `labs/replay.html` directly. The page has everything it needs to run offline.

1. Decide what you know about p3 before the late event arrives.
2. Inspect the new capture and compare p3 with the statement.
3. Replay the six events and check how many postings were added.
4. Switch to the revised statement. Identify the payment that still needs a source record.

Change the display between money and cents. Export a CSV at any step to compare snapshots. CSV amounts are integers in minor units. An empty amount means the record is missing. The page uses snapshots from SQLite and resets when you reload it. The [SQL exercises](../sql/README.md) let you rebuild the checks.

## Reproduce the result in Python

Start with [the setup guide](../docs/START_HERE.md) if you are new to Python. In the [late payment investigation](INVESTIGATION.md), load two batches, compare cash totals and try a different CSV statement. You can run it in memory with `python -m fintech_lab.investigate`.

## Save a database and report

```bash
python -m fintech_lab --out work/lab-first-run
python -m unittest discover -s tests -v
```

The demo writes a SQLite database and JSON report. Use a new output directory for a clean baseline; repeats deliberately show duplicates. Trace p1, p2, p3, and p9 through the [dictionary](../docs/DATA_DICTIONARY.md) and [monetary walkthrough](../docs/MONEY_CORRECTNESS.md).

## Try these changes

- Add a late event and observe its old business day.
- Repeat an event with a new receipt timestamp and verify unchanged amounts.
- Change an accepted ID's amount and observe rollback.
- Delete a posting and trigger a failed invariant.
- Insert a late SCD2 change and inspect boundaries.
- Change external confirmation and compare mismatch, missing, and unexpected outcomes.
- Compare feature values before and after knowledge time.

Keep personal scripts under `work/`, import lab functions, and use separate temporary databases. Do not modify public fixtures merely to pass checks.

[Fault drills](fault-drills.md) provide snippets; [forty exercises](../practice/README.md) provide starters and grading; [extensions](STACK_EXTENSIONS.md) connect principles with real tools.

For longer workflows, use the [scenario labs](../challenges/README.md). They combine transaction boundaries, historical lookup, reconciliation, backup recovery, and training-data availability rather than testing one rule at a time.
