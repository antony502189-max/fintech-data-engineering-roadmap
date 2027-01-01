# How to verify the roadmap

Run these commands from the repository root in a Git checkout with Python 3.12+ and SQLite. No third-party Python packages are needed. Check [GitHub Actions](https://github.com/antony502189-max/fintech-data-engineering-roadmap/actions/workflows/ci.yml) for the result on a particular commit. The matrix runs on Ubuntu and Windows with Python 3.12 and 3.14.

| Command | What it checks |
|---|---|
| `python -m unittest discover -s tests -v` | Ingestion, journal, settlement, history, features, command-line tools, browser fixtures and grading regressions |
| `python practice/run.py verify` | 40 supplied exercise solutions against 100 public cases |
| `python challenges/run.py verify` | 8 supplied scenario solutions against 28 cases |
| `python scripts/check_sql.py` | 5 journal, 3 late-cash and 5 reconciliation results |
| `python scripts/check_docs.py` | Local Markdown links and simple section anchors, 100 lesson titles and paths, 48 guide examples and SQL file pairs |
| `python scripts/check_english.py` | Cyrillic characters in tracked and unignored text files |
| `python -m fintech_lab --out work/ci-demo` | End-to-end ingestion, replay, journal checks and report generation |

The verification commands run the supplied solutions. Use [grade](../practice/README.md#keep-track-of-your-work) or the [personal SQL commands](../sql/README.md) for your work. The intentionally incomplete starters should fail. The progress files are a local convenience and contain no proof of authorship.

## Reproduce the investigation

```bash
python -m fintech_lab.quickstart
python -m fintech_lab.investigate
python -m fintech_lab.investigate --statement labs/processor_update.csv
```

1. Replaying all six events should insert zero rows. The p3 difference is −100 USD cents and the shop record for p9 is missing.
2. The late event changes the January 1 USD total from 9700 to 12200 cents. The invalid control row is quarantined. No EUR total changes.
3. The revised statement matches p3. Only p9 remains open. See [the full calculation](../labs/INVESTIGATION.md).

## Check the offline lab

[The HTML file](../labs/replay.html) embeds four SQLite snapshots. The [fixture tests](../tests/test_browser_lab.py) rebuild them, compare the first two with the command-line investigation and check the replay and correction. The browser does no database work. After changing synthetic data, run `python scripts/sync_replay.py`, review the data diff and recheck each question and hint.

Where `google-chrome` or `google-chrome-stable` is on the executable path, the unit suite also opens a temporary copy in headless Chrome with two requested window sizes. It checks the table, units, hints, correct answers, completion and reset. The test reports a skip when Chrome is unavailable. To check downloads manually, export each step and compare p3. Its expected amount is initially blank, then 2500. Its difference is blank, −100, −100 and 0, in that order. The p9 difference stays blank.

## What errors can pass a check?

| Defect | Evidence |
|---|---|
| Both postings use the wrong currency | A zero sum alone misses it. [SQL 05](../sql/exercises/05-ledger.sql) and `assert_balanced` compare with the source currency. |
| Both signed amounts double | The journal still balances. [The source check](../fintech_lab/warehouse.py) in `assert_journal` detects it. |
| Two differences cancel | A grand total can agree. [SQL 07](../sql/exercises/07-reconcile.sql) compares each payment and currency independently. |
| A helper imported by a personal answer changes | The saved answer and fixture fingerprints can stay current. Run `grade` again. |

## Boundaries

These checks use synthetic data and trusted local code. They do not measure performance at scale, regulatory compliance, bank settlement, live cloud services, Kafka, Spark or LLM behavior. See [stack extensions](../labs/STACK_EXTENSIONS.md). The documentation checks do not fetch external links, verify video playback or assess the quality of translations. [Earlier releases](../CHANGELOG.md) had different checks.
