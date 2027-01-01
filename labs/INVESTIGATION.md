# Why did the January 1 report change?

A shop saved its daily totals on January 2. On January 3 a payment arrived for January 1. Find out which total to revise, whether the statement agrees and what still needs investigation.

For a visual walkthrough, try the [four-step offline lab](README.md#follow-a-payment-in-your-browser). The Python investigation below also sends an invalid control row to quarantine. It has no effect on the totals.

Use the [setup guide](../docs/START_HERE.md#2-run-the-lab-on-your-computer) if this is your first run. Work from the repository root with Python 3.12+ and SQLite. You can also solve the first four questions on paper. All dates are in 2026 and all times are UTC.

## 1. Predict the total

These are the [six events](../fintech_lab/synthetic.py) behind the quickstart. Every amount is a positive integer in **minor units**. For USD and EUR, 100 minor units make one dollar or euro. Use the event type to decide whether to add or subtract.

| Event | Payment | Action | Amount | Happened | Arrived |
|---|---|---|---:|---|---|
| e1 | p1 | Capture | 10000 USD cents | Jan 1 | Jan 1 |
| e2 | p1 | Fee | 300 USD cents | Jan 1 | Jan 1 |
| e3 | p1 | Refund | 2000 USD cents | Jan 2 | Jan 2 |
| e4 | p2 | Capture | 5000 EUR cents | Jan 1 | Jan 1 |
| e5 | p2 | Fee | 100 EUR cents | Jan 1 | Jan 1 |
| e6 | p3 | Capture | 2500 USD cents | Jan 1 | Jan 3 |

**Your turn.** Cover e6. What was the January 1 USD total at the end of January 2? Uncover e6. Which day changes?

<details>
<summary>Check the arithmetic</summary>

The original total was `10000 - 300 = 9700` USD cents. The late payment adds `2500`, bringing January 1 to `12200` ($122.00). The January 2 refund stays on January 2 at `-2000`. EUR stays separate at `5000 - 100 = 4900`. The **payment** p1 totals `7700` across both days, while a **daily** total can include several payments.

</details>

## 2. Watch two loads

```bash
python -m fintech_lab.investigate
```

The [program](../fintech_lab/investigate.py) loads events received before January 3 at 00:00 UTC, saves the query results, then loads the remaining event and replays all six valid events. It uses a fresh in-memory SQLite database every time.

```mermaid
flowchart TD
    A["Jan 1 · p3 captured for $25"] --> B["Jan 2 · Report lacks e6"]
    B --> C["Jan 3 · e6 arrives"]
    C --> D["Two dates for one event"]
    D -->|Event date| E["Jan 1 · Add 2500 USD cents"]
    D -->|Receipt date| F["Jan 3 · Record arrival"]
    classDef cash fill:#d6f5eb,stroke:#16775f,color:#103e34
    classDef time fill:#e3efff,stroke:#356aa0,color:#163e68
    class E cash
    class F time
```

Read the two dates as different questions. **Event time** tells us where the money belongs. **Receipt time** tells us when the warehouse could know about it. The daily cash view uses event time. The saved first result shows what the shop could report earlier.

**Your turn.** Why are there only 12 journal entries after the replay? What happened to the extra row with amount `"900"`?

<details>
<summary>Check the quality controls</summary>

Five events pass the first load. One deliberately malformed control row has text where an integer is required. The loader puts it in **quarantine**, a table for rejected records and their reasons. The late event brings the accepted count to six. Each creates two opposite signed postings, so `6 × 2 = 12`. Replaying the six event IDs with the same business data creates no new postings. This is **idempotency**. The invalid control row is sent only once.

A conflicting amount under an accepted ID would roll back the batch. See [the data flow and transaction boundary](../docs/ARCHITECTURE.md).

</details>

## 3. Compare two sources

The **processor** supplies a separate settlement statement. **Reconciliation** compares its number against ours for each payment and currency. To isolate the effect of the late event, the lab compares both internal snapshots with the *same* undated statement. This experiment makes no claim about when a statement was available.

Look for these lines in the output.

```text
2026-01-01 USD  9700 -> 12200
p3 USD  unexpected_external -> amount_mismatch
```

**Your turn.** Why does p3 change status? Can you calculate a difference for p9?

<details>
<summary>Check the comparison</summary>

Initially only the processor has p3. Once e6 arrives, both sides have p3, but the processor reports `2400` USD cents against `2500` expected. The difference is `external - expected = -100`, a one-dollar shortfall. For p9 only the external `500` is known. Its difference stays unknown (`n/a`). See [the four possible outcomes](../docs/FIRST_WIN.md#how-to-classify-a-payment).

</details>

## 4. Try a revised statement

Suppose a second synthetic statement arrives. In [processor_update.csv](processor_update.csv), only p3 changes from `2400` to `2500`. Predict the remaining exception, then run the command.

```bash
python -m fintech_lab.investigate --statement labs/processor_update.csv
```

<details>
<summary>Check what changed and what stayed fixed</summary>

p3 is now `matched` with a zero difference. p9 remains `unexpected_external`. Internal events, journal entries and the three daily totals stay the same. A change to an independent statement does not rewrite the payment history.

For another test, save a personal copy as `work/missing.csv` after step 5. Remove the p2 line from that copy and pass `--statement work/missing.csv`. Expect `missing_external` for p2 with an unknown difference. Keeping the line with a zero amount would instead produce `amount_mismatch` with a difference of `-4900` EUR cents.

</details>

Use only synthetic CSVs. Keep the header `payment_id,currency,net_minor`, one row per payment and currency, an ID like `p3`, a [supported currency](../docs/DATA_DICTIONARY.md) and a signed integer amount. An invalid statement stops the comparison. Individual malformed payment events follow the separate quarantine rule.

**Optional Telegram preview.** Add `--telegram-preview` to either investigation command to print an alert in the terminal. It shows counts only. There is no sender, network call, account or token.

```bash
python -m fintech_lab.investigate --statement labs/processor_update.csv --telegram-preview
```

```text
Synthetic lab | quarantined=1 | unexpected_external=1
```

One rejected test row and one settlement exception need different checks. Inspect the input type for the first, then check the [statement scope and payment history](../docs/INCIDENT_RUNBOOKS.md) for the second.

## 5. Ask the database yourself

The full demo saves the original six valid events and the original statement results. It omits the investigation's extra invalid row. The second command uses the SQLite program included with Python 3.12+.

```bash
python -m fintech_lab --out work/demo
python -m sqlite3 work/demo/warehouse.db "SELECT COUNT(*), COUNT(DISTINCT payment_id) FROM raw_events"
```

You should see `(6, 3)`. `FROM` chooses a table. `COUNT(*)` counts rows. `COUNT(DISTINCT payment_id)` counts different payments. The database is saved now, so repeating the first command will find duplicates.

**Your turn.** Replace the counts with the columns you want to inspect. Which payment arrived two days late?

<details>
<summary>Run the lookup and check your answer</summary>

```bash
python -m sqlite3 work/demo/warehouse.db "SELECT payment_id, event_time, received_at FROM raw_events WHERE event_id = 'e6'"
```

`WHERE` keeps only the row for e6. You should see p3, January 1 at 12:00 UTC and January 3 at 12:00 UTC.

</details>

## 6. Try a small SQL task

Find the net change to each earlier day and currency caused by late events. Work in a copy of the [starter](../sql/exercises/06-late-cash.sql). Open that file in a text editor, then use **Save As** to save it as `work/late-cash.sql` after step 5 and replace the `TODO` query. The checker supplies a UTC time named `:cutoff`. Include events that happened **before** it and arrived **at or after** it. Add captures and subtract fees and refunds. Return the event date, currency and signed integer change, sorted by date then currency.

```bash
python scripts/check_sql.py --late-cash work/late-cash.sql
```

The untouched starter fails on purpose. On the first case, expect one row, `('2026-01-01', 'USD', 2500)`. A second case has no late events. A third checks the exact boundary, several dates, both currencies and negative changes.

<details>
<summary>See the answer and verify it</summary>

The [SQLite solution](../sql/solutions/06-late-cash.sql) uses `WHERE` to choose late events, `CASE` to assign each sign and `GROUP BY` to combine rows that share a business date and currency. The first ten characters of each normalized UTC timestamp give the date. Grouping by `received_at` would put the change on the wrong day.

```bash
python scripts/check_sql.py --late-cash sql/solutions/06-late-cash.sql
```

Expect three `PASS` lines. This checks the provided solution. Run the command with your own file to test your work.

</details>

**Finish the investigation.** Write two sentences stating which total changed, what evidence caused the change and which payment still needs review. Rebuild the comparison in [SQL 07](../sql/README.md) or continue with [E05 on row counts](../practice/E05.md), [E26 on reconciliation](../practice/E26.md) or [C07 on misleading SQL](../challenges/C07.md).
