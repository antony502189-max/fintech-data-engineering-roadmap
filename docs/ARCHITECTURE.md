# Teaching warehouse architecture

A payment system handles a purchase. A **data warehouse** (DWH) keeps a history for analysis. This lab uses SQLite for the warehouse, a small database that runs inside Python. Follow the [six events](DATA_DICTIONARY.md#fixed-fixture) through the two diagrams.

## From delivery to storage

```mermaid
flowchart TD
    S["Extract events"] --> T["Transform and validate"]
    T --> C{"Valid fields?"}
    C -->|No| Q["Quarantine"]
    C -->|Yes| I{"Known ID?"}
    I -->|New| W["Load event + pair"]
    I -->|Same data| D["Skip duplicate"]
    I -->|Changed data| B["Roll back batch"]
    classDef keep fill:#d6f5eb,stroke:#16775f,color:#103e34
    classDef review fill:#fff0d6,stroke:#b26812,color:#693903
    class W keep
    class Q,B review
```

**ETL** means extract, transform and load. The [source](../fintech_lab/synthetic.py) supplies events. The [contract](../fintech_lab/contracts.py) checks fields and normalizes timestamps to UTC. The [loader](../fintech_lab/warehouse.py) converts a positive amount into signed postings and saves them with the event. The teaching table `raw_events` holds validated, normalized rows. Invalid rows go to `quarantine` with a reason.

A **database transaction** groups changes that must succeed together. Here one batch is a transaction. A conflict rolls back all new writes from that batch, including any quarantine rows. Earlier committed batches survive. This use of “transaction” describes a database guarantee. A customer payment can span multiple batches.

## From stored rows to answers

```mermaid
flowchart TD
    R["6 raw events"] --> M["3 daily totals"]
    R --> P["3 payment totals"]
    R --> F["Captures by cutoff"]
    P --> X{"Same net?"}
    E["4 statement keys"] --> X
    X -->|Yes| Y["Match · p1, p2"]
    X -->|No or missing| N["Review · p3, p9"]
    classDef keep fill:#d6f5eb,stroke:#16775f,color:#103e34
    classDef review fill:#fff0d6,stroke:#b26812,color:#693903
    class Y keep
    class N review
```

These counts describe the original quickstart after all events arrive. A statement key is the combination of payment ID and currency. Check all keys that occur on either side. A **mart** is data organized to answer a particular question. Here the [daily mart](../fintech_lab/schema.sql) is a SQL view that calculates totals when queried. The [comparison](../fintech_lab/reconcile.py) uses a separate grouping by payment and currency. Combining the daily rows with statement rows directly would lose payment identity.

| Question | One row or result represents | Example |
|---|---|---|
| What happened? | One accepted event | e6 captured 2500 USD cents for p3 |
| How was it recorded? | One account posting for an event | e6 adds 2500 to the processor receivable and has an opposite entry |
| Which day changed? | One UTC event date and currency | January 1 USD moves from 9700 to 12200 |
| Did the processor agree? | One payment and currency on either side | p3 differs by −100 USD cents |
| What did we know then? | Captures for one payment and currency at a cutoff | p3 contributes zero before e6 arrives |

Try `python -m fintech_lab.investigate` to see the [two snapshots](../labs/INVESTIGATION.md), or inspect the [full data dictionary](DATA_DICTIONARY.md).

## Data and boundaries

Identical business payloads under one event ID are duplicates despite changed delivery timestamps. A changed amount under an accepted ID raises a conflict and rolls back the batch. Accepted events are retained; business corrections need a separate model not implemented here.

## Monetary perspective

Capture produces `+processor_receivable` and `-merchant_payable`; refund reverses these signs. Fees produce `-processor_receivable` and `+processing_expense`. This signed teaching model does not define a real business's chart of accounts.

`assert_balanced` requires two postings per source event in its own currency and a zero sum. `assert_journal` adds checks for account names, signs and amounts against the source. It relies on the `(event_id, account)` primary key. [Reconciliation](../fintech_lab/reconcile.py) compares net amounts from `raw_events` with the external statement by payment and currency. A defect confined to `ledger_entries` can leave that comparison unchanged. Try [lesson 062](../roadmap/07-fintech/062-double-entry.md) to isolate these checks.

## Time and history

The mart groups UTC event dates. e6 arrives January 3 but belongs to January 1. The view computes current results on reading; physical incremental updates are a separate exercise.

`scd.py` maintains valid intervals [from,to); late changes split intervals. It replaces prior knowledge and is not bitemporal audit. `features.py` requires event_time < decision_at and received_at <= decision_at, illustrating knowledge-time constraints for immutable events.

| Scenario | Behavior |
|---|---|
| Same ID and business payload | Duplicate, no extra money |
| Same ID and different amount | Conflict, batch rollback |
| Missing field or wrong type | Row quarantine |
| Exception before batch commit | New batch writes roll back |
| Late event | Original business date retained |
| Missing external payment | Exception, not a confirmed zero |

## Untested boundaries

No HTTP receiver, signatures, Kafka offsets, distributed checkpoints, production IAM, encryption configuration, PCI scope, bank settlement, or physical marts are implemented. Refunds can arrive without capture; cumulative-refund checks are not built in. FX, credit, and AI policies are exercises and capstones.

SQLite has its own typing and transaction behavior. Porting needs dialect, overflow, concurrency, and publication checks. Continue with [stack extensions](../labs/STACK_EXTENSIONS.md).
