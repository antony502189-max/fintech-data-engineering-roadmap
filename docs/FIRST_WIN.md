# Your first win: find the missing dollar

**Question:** Your payment journal balances. Does that mean the processor paid the correct amount?

In this experiment, you will ingest six synthetic events, replay them without
double counting, and find two settlement exceptions. No package installation,
cloud account, API key, or SQL knowledge is needed. Requires Python 3.12+ with
`sqlite3`. Start with [setup and the ZIP option](START_HERE.md#2-run-the-lab-on-your-computer) if you do not have Git.

For a visual version, [open the offline lab](../labs/README.md). It starts before the sixth event arrives. The quickstart below begins with all six events and uses the original statement.

## Run it

If you already extracted the ZIP, run only the last line from the extracted folder.

```bash
git clone https://github.com/antony502189-max/fintech-data-engineering-roadmap.git
cd fintech-data-engineering-roadmap
python -m fintech_lab.quickstart
```

On Windows, use `py -3` if `python` is unavailable. Run from the repository root.
Every run starts with a new in-memory database. It saves no database or report.

## Read the evidence

The first delivery inserts six events. The repeated delivery inserts zero and
recognizes six duplicates. A **journal** records each event as two entries.
For the p3 capture, the journal records +2500 on one account and −2500 on
the other. They add up to zero. This tells us the pair balances. We still
need the processor's statement to check the amount.

The table uses **minor units**. In USD and EUR, 100 cents make one dollar
or euro. Calculate the difference by subtracting the expected amount from
the external amount.

| Payment | Currency | Expected minor units | External minor units | External minus expected | Result |
|---|---|---:|---:|---:|---|
| p1 | USD | 7700 | 7700 | 0 | Matched |
| p2 | EUR | 4900 | 4900 | 0 | Matched |
| p3 | USD | 2500 | 2400 | -100 | Amount mismatch |
| p9 | USD | Unknown | 500 | Unknown | Unexpected external payment |

For p1, capture minus fee minus refund is `10000 - 300 - 2000 = 7700`.
For p3, the processor reports $24.00 against an expected $25.00, a $1.00 shortfall.
For p9, there is no internal payment, so the expected amount is unknown.
USD and EUR remain separate. These signed pairs simplify bank accounting for the lab.

**Takeaway:** replay safety, journal balance, and settlement reconciliation are
three different checks. Passing one does not establish the others.

## How to classify a payment

Compare one **payment ID and currency** at a time. Include every key seen on either side. A processor statement is an independent list of payment totals. Reconciliation checks whether these totals agree with our events.

```mermaid
flowchart TD
    K{"Which side has it?"}
    K -->|Shop only| M["Missing externally"]
    K -->|Both| V{"Same amount?"}
    K -->|Processor only| U["Unexpected · p9"]
    V -->|Yes| Y["Match · p1, p2"]
    V -->|No| N["Mismatch · p3"]
    classDef good fill:#d6f5eb,stroke:#16775f,color:#103e34
    classDef review fill:#fff0d6,stroke:#b26812,color:#693903
    class Y good
    class M,U,N review
```

**Try it.** If the statement omitted p2, the shop would still have a EUR payment. The result would be `missing_external`. If it listed p2 with a zero amount, the result would be `amount_mismatch`. The difference between an absent row and a known zero matters.

## Make one change

Predict what happens if the processor reports `2500` for p3. Run this command with the [revised synthetic statement](../labs/processor_update.csv). Your original files stay unchanged.

```bash
python -m fintech_lab.investigate --statement labs/processor_update.csv
```

p3 becomes `matched` and p9 stays `unexpected_external`. The [full investigation](../labs/INVESTIGATION.md) also explains why p3 was missing earlier and how to inspect the data with SQL.

## Choose your next step

- New to Python: initialize [E01](../practice/E01.md), implement `solve(data)`, and grade it.
- Comfortable with SQL: try [E05](../practice/E05.md) on event versus payment grain.
- Want a harder investigation: open [the scenario guide](../challenges/README.md) and try C07's SQL bug hunt.
- Want saved evidence: run `python -m fintech_lab --out work/first-win` to write a database and JSON report, including late-event features.

If this helped, a voluntary star makes the project easier to find again. A useful
bug report includes the command, Python version, and expected versus actual output.
See [contribution guidance](../CONTRIBUTING.md) and [learning paths](LEARNING_PATHS.md).
