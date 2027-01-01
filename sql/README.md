# Three SQLite investigations

Can the journal balance while the processor reports a different amount? Use the same synthetic payments as the [interactive lab](../labs/README.md) to test three independent questions. Each query runs against a fresh in-memory SQLite fixture. Python 3.12+ with SQLite is enough.

## Try a query

1. From the repository root, run `python -m fintech_lab --out work/demo`. This creates a `work/` folder and a sample database for exploration.
2. Open one starter below. Use **Save As** to copy it into `work/` with the same filename. Keep the starter intact.
3. Replace the placeholder with one SQLite query. Run the corresponding command below. The placeholders fail on purpose. The checker creates its own tables independently of `work/demo/warehouse.db`.

| Question | Starter | Check your answer |
|---|---|---|
| Are the postings complete and balanced in the source currency? | [05-ledger.sql](exercises/05-ledger.sql) | `python scripts/check_sql.py --journal work/05-ledger.sql` |
| Which past daily totals changed after a cutoff? | [06-late-cash.sql](exercises/06-late-cash.sql) | `python scripts/check_sql.py --late-cash work/06-late-cash.sql` |
| Does every payment agree with the statement? | [07-reconcile.sql](exercises/07-reconcile.sql) | `python scripts/check_sql.py --reconcile work/07-reconcile.sql` |

Use integer minor units. Keep currencies separate and sort the output as specified in the starter. A failed check shows the first failing fixture and its expected and actual rows.

## Read the evidence

- **05 · Journal.** Start with every event in `raw_events`. A missing pair has no rows in `ledger_entries`. Two offsetting EUR postings for a USD event also fail. The five checks cover intact, unbalanced, absent, misdenominated and incomplete or extra postings. A balanced pair can still use the wrong amount.
- **06 · Late cash.** The checker binds `:cutoff`. Include events that happened strictly before that instant and arrived at or after it. Use the event date for the report. The three checks include an empty result and exact cutoff boundaries. See the [walkthrough](../labs/INVESTIGATION.md#6-try-a-small-sql-task).
- **07 · Reconciliation.** The checker adds a `statement(payment_id, currency, net_minor)` table with a unique row per payment and currency. This table exists only in the checker. Compare it with signed sums from `raw_events`. The five checks include empty inputs, equal captures, offsetting discrepancies and a payment that appears in two currencies.

In the original statement, p3 is short by 100 USD cents. The shop has no p9. A known zero and an absent amount have different meanings.

| payment_id | currency | expected_minor | actual_minor | delta_minor | status |
|---|---|---:|---:|---:|---|
| p3 | USD | 2500 | 2400 | -100 | amount_mismatch |
| p9 | USD | NULL | 500 | NULL | unexpected_external |

<details>
<summary>Compare your approach with the three reference queries</summary>

[Journal](solutions/05-ledger.sql) · [Late cash](solutions/06-late-cash.sql) · [Reconciliation](solutions/07-reconcile.sql)

Run `python scripts/check_sql.py` to check all three references. Expect 13 `PASS` lines. To test a personal file, use its command from the table above. Read the [fixture definitions](../scripts/check_sql.py) and try to construct a fourth payment that would fool a total-only comparison.

</details>

Next, try [E26](../practice/E26.md) or [the SQL bug hunt](../challenges/C07.md). See the [schema](../fintech_lab/schema.sql) and [SQL patterns](../docs/SQL_PATTERNS.md) for more examples.
