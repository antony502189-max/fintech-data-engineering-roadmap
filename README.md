# ![Fintech Data Engineering Roadmap](assets/cover.webp)

**Learn data engineering by following a payment from checkout to settlement.** Build a small warehouse with Python and SQLite, catch duplicate events, and explain why a balanced journal can still be a dollar short.

[![Validate curriculum and lab](https://github.com/antony502189-max/fintech-data-engineering-roadmap/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/antony502189-max/fintech-data-engineering-roadmap/actions/workflows/ci.yml) &nbsp; [100 lessons](roadmap/README.md) · [40 exercises](practice/README.md) · [8 scenario labs](challenges/README.md) · [4 capstones](projects/README.md) · [MIT](LICENSE)

## Find the missing dollar

A shop records a payment on January 1. Its data reaches the warehouse on January 3. **Which day's report changes?** Follow the late payment, replay the batch and compare two versions of the processor's statement.

**Try it in your browser.** Open [replay.html](labs/replay.html) on GitHub, click **Download raw file** and open the saved file in your browser. Answer four questions, inspect the events and export your evidence as CSV. Everything runs offline with synthetic data. You can also [work through the investigation on paper](labs/INVESTIGATION.md).

**Prefer Python?** Use Python 3.12+ with SQLite. The core lab needs no extra packages, cloud account or API key. [Start from zero](docs/START_HERE.md) or [download the ZIP](https://github.com/antony502189-max/fintech-data-engineering-roadmap/archive/refs/heads/main.zip) if you don't use Git.

```bash
git clone https://github.com/antony502189-max/fintech-data-engineering-roadmap.git
cd fintech-data-engineering-roadmap
python -m fintech_lab.quickstart
```

Each quickstart uses a fresh database. Look for six inserts followed by six duplicates on replay. Then compare these rows in the [settlement report](docs/FIRST_WIN.md).

| Payment | Shop | Processor | What can you conclude? |
|---|---:|---:|---|
| p1 | $77 | $77 | A capture of 100 USD less a 3 USD fee and a 20 USD refund agrees with the statement. |
| p3 | $25 | $24 | The processor reports one dollar less than expected. |
| p9 | Unknown | $5 | The shop has no matching record. The difference is unknown. |

## Choose your next step

| Goal | Start with | What you will produce |
|---|---|---|
| Understand the basics | [First payment](docs/START_HERE.md) → [Learning paths](docs/LEARNING_PATHS.md) | A trace from three events to one payment and two daily reports |
| Practice SQL | [Three SQLite exercises](sql/README.md) → [Debug a misleading join](challenges/C07.md) | Queries that expose missing rows, late cash and monetary errors |
| Build a pipeline | [Payments lab](labs/README.md) → [Replay and rollback](challenges/C01.md) | A local SQLite warehouse, a JSON report and evidence of safe retries |
| Practice recovery | [Incident runbooks](docs/INCIDENT_RUNBOOKS.md) → [Restore a backup](challenges/C06.md) | A recovery trace that shows when a checkpoint may advance |
| Design a portfolio project | [Architecture](docs/ARCHITECTURE.md) → [Capstone briefs](projects/README.md) | A working design, acceptance checks and an explanation of its limits |

The [full curriculum](roadmap/README.md) covers ten modules from Python, SQL and data modeling through CDC, orchestration, reliability, security and AI. Use the [glossary](docs/GLOSSARY.md), [data dictionary](docs/DATA_DICTIONARY.md) and [reading and video list](resources/README.md) alongside the lessons.

## Save a warehouse and practice locally

From the repository root, save the demo and check how many events belong to distinct payments.

```bash
python -m fintech_lab --out work/demo
python -m sqlite3 work/demo/warehouse.db "SELECT COUNT(*), COUNT(DISTINCT payment_id) FROM raw_events"
```

Expect `(6, 3)`. Open `work/demo/report.json` to inspect totals. A second run keeps the same database. Use a new output directory for a fresh start.

To solve [E01](practice/E01.md), run `python practice/run.py init E01` and edit `work/answers/E01.py`. Then run the commands below. The untouched starter fails by design.

```bash
python practice/run.py grade E01
python practice/run.py status
```

Your answers and progress stay in `work/`. The [scenario labs](challenges/README.md) use the same commands with `challenges/run.py`.

## Verify the repository

```bash
python -m unittest discover -s tests -v
python practice/run.py verify
python challenges/run.py verify
python scripts/check_sql.py
python scripts/check_docs.py
python scripts/check_english.py
```

The two `verify` commands test the supplied references across 100 exercise cases and 28 scenario cases. The SQL checker adds 13 query checks. See [what the tests cover](docs/VALIDATION.md) and [runs on Windows and Ubuntu](https://github.com/antony502189-max/fintech-data-engineering-roadmap/actions).

## Contribute

[Report a confusing step](https://github.com/antony502189-max/fintech-data-engineering-roadmap/issues/new?template=learning.yml) · [Ask a question](https://github.com/antony502189-max/fintech-data-engineering-roadmap/discussions) · [Contributing guide](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

Maintained by [@antony502189-max](https://github.com/antony502189-max). A small example that breaks a query or a clearer explanation of one lesson makes a useful first contribution. Please use synthetic inputs only.

## Scope and provenance

This is a teaching model with simplified accounting. See [stack extensions](labs/STACK_EXTENSIONS.md) for integrations beyond the local lab. The examples provide no production or regulatory assurance.

The first edition used AI assistance. [Provenance](docs/PROVENANCE.md) explains the initial commit schedule and why those timestamps do not establish development dates. The [MIT license](LICENSE) covers this project. External resources retain their own licenses.
