# Fintech Data Engineering Roadmap

A shop takes a $100 payment. After a fee and a partial refund, the processor reports $77. **Does that add up?** Follow the payment into a data warehouse (DWH), a place to keep records for analysis. Then investigate another payment with a missing dollar.

[![Payment p1 in USD. A $100 capture minus a $3 fee and a $20 refund leaves $77, matching the processor statement.](assets/payment-trace.svg)](docs/FIRST_WIN.md)

[Start from zero](docs/START_HERE.md) · [Five-minute experiment](docs/FIRST_WIN.md) · [Late payment lab](labs/INVESTIGATION.md) · [100 lessons](roadmap/README.md) · [40 exercises](practice/README.md) · [8 scenario labs](challenges/README.md)

## Find a missing dollar in five minutes

Use Python 3.12+ with SQLite. The examples run offline on synthetic data with no extra packages or accounts. **New to the terminal?** [Download a ZIP, check your setup or follow on paper](docs/START_HERE.md). If you have Git, run these commands one line at a time.

```bash
git clone https://github.com/antony502189-max/fintech-data-engineering-roadmap.git
cd fintech-data-engineering-roadmap
python -m fintech_lab.quickstart
```

Run all Python commands from the folder containing `README.md`. If needed, use `python3` on macOS or Linux, or `py -3` on Windows.

| Look for | What it tells you |
|---|---|
| `6 events inserted`, then `0 inserted, 6 duplicates` | A second delivery adds no extra money. |
| `p3`, USD, `2500` expected and `2400` external | The statement is short by 100 cents even though the journal balances. |
| `p9`, USD, `n/a` expected and `500` external | The shop has no matching record. The difference is unknown. |

The [walkthrough](docs/FIRST_WIN.md) shows how to classify all four payments. Every quickstart uses a fresh in-memory database.

## Why did the January 1 total change?

```bash
python -m fintech_lab.investigate
python -m fintech_lab.investigate --statement labs/processor_update.csv
```

The first run shows how a January 3 delivery changes January 1 from `9700` to `12200` USD cents. The second uses a revised synthetic statement. Which exception remains? [Try the investigation](labs/INVESTIGATION.md) for a timeline, questions with answers, a first SQLite query and a graded SQL task. An optional Telegram preview prints counts locally.

## Save the full demo and start practicing

```bash
python -m fintech_lab --out work/demo
python -m sqlite3 work/demo/warehouse.db "SELECT COUNT(*), COUNT(DISTINCT payment_id) FROM raw_events"
```

The query returns `(6, 3)`. Six events describe three internal payments. The full demo saves `work/demo/warehouse.db` and `work/demo/report.json`. Look for these results on the first run.

- January 1 net cash of 12200 USD cents and 4900 EUR cents, followed by −2000 USD cents on January 2.
- Two matches, a p3 difference of −100 USD cents and an unexpected external p9.
- A p3 capture total of zero before the late event was known and 2500 USD cents after it arrived.

Reusing the same directory retains the database, so even the first load will find duplicates. Choose a new `--out` directory for a fresh run.

Ready to write Python? Start with [E01](practice/E01.md). Run `python practice/run.py init E01`, implement `solve(data)` in `work/answers/E01.py`, then run `python practice/run.py grade E01`. An unfinished starter fails by design.

## What you will build

| Section | Outcome |
|---|---|
| [100 lessons](roadmap/README.md) | Concepts, fintech examples, implementation steps, tasks, failure modes, acceptance checks, and primary sources |
| [40 exercises](practice/README.md) | Forty starters, forty references, ninety verification cases, and a grading CLI |
| [8 scenario labs](challenges/README.md) | Multi-batch rollback, temporal joins, payout allocation, schema migration, bitemporal reports, real backup recovery, a SQL bug hunt, and leakage-safe training data |
| [Payments lab](labs/README.md) | SQLite, synthetic events, exact money, idempotency, journal checks, reconciliation, SCD2, and point-in-time features |
| [Architecture](docs/ARCHITECTURE.md) | Data flow, transaction boundaries, and teaching-model limitations |
| [Resources](resources/README.md) | [Videos](resources/VIDEOS.md), official documentation and [articles](resources/ARTICLES.md) from Stripe, Monzo and Uber |
| [Capstone projects](projects/README.md) | Four project specifications and an acceptance rubric |
| [AI workflow](docs/AI_WORKFLOW.md) | SQL verification, RAG permissions, injection, evaluation, and synthetic inputs |
| [Operations](docs/INCIDENT_RUNBOOKS.md) | Investigation of missing, late, and incorrect monetary events |

## Learning sequence

| Module | Focus | Practice |
|---|---|---|
| 01. Foundations | Python, Git, tests, APIs, containers, time, and money | E01–E04 |
| 02. SQL | Grain, joins, NULL, windows, transactions, indexes, incremental models | E05–E08 |
| 03. Modeling | Layers, facts, dimensions, SCD2, bitemporal history, Vault, metrics | E09–E12 |
| 04. Ingestion | Batch, webhooks, CDC, schema evolution, outbox, replay | E13–E16 |
| 05. Storage | Parquet, partitions, Iceberg, warehouses, Spark, Kafka, event time | E17–E20 |
| 06. Transformation | dbt, DAGs, retries, backfill, publication, CI, migrations | E21–E24 |
| 07. Fintech | Lifecycle, ledger, reconciliation, refunds, FX, credit, fraud | E25–E28 |
| 08. Reliability | Quality, latency, observation, incidents, backups, drills | E29–E32 |
| 09. Platform | IAM, personal data, secrets, encryption, retention, IaC, FinOps | E33–E36 |
| 10. AI and growth | Assistants, RAG, injection, evals, features, portfolio | E37–E40 |

Choose a [learning path](docs/LEARNING_PATHS.md) for beginners, analysts, backend engineers, or experienced data engineers. A first pass may take 200–400 hours; deeper tool integrations and capstones take additional time. Progress is measured by verifiable artifacts, not video hours.

## Verify the repository

```bash
python -m unittest discover -s tests -v
python practice/run.py verify
python challenges/run.py verify
python scripts/check_docs.py
python scripts/check_sql.py
python scripts/check_english.py
```

CI checks Windows and Ubuntu with Python 3.12 and 3.14. `verify` validates references; `grade` checks your solution. Starters intentionally fail before implementation. See [verification evidence](docs/VALIDATION.md) and [GitHub Actions](https://github.com/antony502189-max/fintech-data-engineering-roadmap/actions).

## After the foundation exercises

Work through the [eight scenario labs](challenges/README.md) before your capstone. They include 28 independently specified cases and observable multi-stage results. C07 begins with runnable incorrect SQL: find the monetary bug and repair it. Other starters require an implementation. Initialize with `python challenges/run.py init C01` and test with `python challenges/run.py grade C01`.

## Scope and provenance

All payment data is synthetic. The lab uses simplified signed accounting and does not implement real bank settlement, production Kafka, cloud IAM, or regulatory certification. Platform and AI exercises simulate principles locally; [stack extensions](labs/STACK_EXTENSIONS.md) describe further integration work. Retention examples do not establish legal requirements.

The first edition was authored with AI assistance, with executable examples checked and external resources attributed. [Provenance](docs/PROVENANCE.md) explains the substantive construction steps and maintainer-requested January–October 2026 commit schedule. Scheduled timestamps do not establish when the work actually occurred.

## Help improve the project

Star the repository if it helps you learn or teach. Useful contributions include reproducible bugs, additional edge cases, clearer explanations, and updated sources. Read [CONTRIBUTING](CONTRIBUTING.md). For sharing, use the [post and demo guide](community/SHARING.md).

MIT license. External materials retain their own licenses. [Research and related projects](resources/RESEARCH_NOTES.md).
