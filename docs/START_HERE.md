# Start here

A shop takes a $100 payment. The company handling the payment (the processor) charges a $3 fee. The customer gets $20 back the next day. **What should the shop expect from the processor?** You can answer the first question with pencil and paper.

## 1. Follow one payment

A **transaction** here is a purchase. An **event** is one thing that happened to it. The shop records a capture (the payment goes through), a fee (a processing cost) and a refund (money returned). The processor supplies a second record, the **settlement statement**, showing its net amount for that payment.

![For payment p1, a $100 capture minus a $3 fee and a $20 refund leaves $77. The statement agrees.](../assets/payment-trace.svg)

Three events share the payment ID `p1`. Each has its own event ID. A **data warehouse** (DWH) stores this history so we can ask questions about it. One table might have a row for each event. Another might have one row per day and currency. What one row represents is called its **grain**.

**Try it without Python.** Open [replay.html](../labs/replay.html) on GitHub and select **Download raw file**. Open the saved file in your browser. Step through the four questions or use the [written example](FIRST_WIN.md) to find a payment that disagrees with the statement.

## 2. Run the lab on your computer

1. Use Python 3.12 or newer with SQLite. If you need Python, start with the [Python downloads page](https://www.python.org/downloads/). Open Terminal on macOS or Linux, or PowerShell on Windows. Run `python --version` and `python -c "import sqlite3"`. No output from the second command means the import worked. If needed, use `python3` on macOS or Linux, or `py -3` on Windows, for every Python command.
2. On the [project page](https://github.com/antony502189-max/fintech-data-engineering-roadmap), choose **Code → Download ZIP** and extract it. Open a terminal in the folder containing `README.md`, `fintech_lab` and `practice`. With Git, you can instead use the [clone commands](FIRST_WIN.md#run-it).
3. Run these commands one at a time. Both use a fresh database in memory. All lab data is synthetic. There are no packages or accounts to set up.

```bash
python -m fintech_lab.quickstart
python -m fintech_lab.investigate
```

Look for `0 inserted, 6 duplicates` in the first output and `9700 -> 12200` in the second. If you see `No module named fintech_lab`, check the folder with `dir` on Windows or `ls` on macOS or Linux. Run commands from the parent of `fintech_lab`. If you see `>>>`, type `exit()` to return to the terminal.

## 3. Learn by answering one question at a time

| Question | Try it | You can move on when you can… |
|---|---|---|
| Why do six events describe only three payments? | [Read the six rows](DATA_DICTIONARY.md#fixed-fixture) and [count them in SQL](../labs/INVESTIGATION.md#5-ask-the-database-yourself) | Explain why counting rows and counting payment IDs differ |
| Why does a report change two days later? | [Investigate a late payment](../labs/INVESTIGATION.md) | Name the day to update and the currency to leave alone |
| How do events reach a report? | [Walk through extraction, transformation and loading](ARCHITECTURE.md) | Trace one valid event and one rejected row |
| Can a balanced journal hide an error? | [Compare two sources](FIRST_WIN.md#how-to-classify-a-payment) | Explain the difference between a wrong amount and an unknown one |
| How would you prove it? | [Try the SQL task](../labs/INVESTIGATION.md#6-try-a-small-sql-task) | Pass the cases and explain one boundary |

## 4. Start writing code

If Python is new, read [functions and tests](../roadmap/01-foundations/003-python.md) and [time and money](../roadmap/01-foundations/009-time-money.md). Then start [E01](../practice/E01.md).

```bash
python practice/run.py init E01
```

Open `work/answers/E01.py` in a text editor. Replace the line with `raise NotImplementedError` inside `solve(data)` with your solution, save and run `python practice/run.py grade E01`. An unfinished copy fails by design. Try `python practice/run.py reference E01` to see how the supplied answer scores. Initialization preserves an existing copy.

Next try [E05 on row counts](../practice/E05.md), [E13 on repeat deliveries](../practice/E13.md) and [E26 on reconciliation](../practice/E26.md). These exercises use their own small inputs.

## 5. Continue at your own pace

Choose a [learning path](LEARNING_PATHS.md) and track your progress in the [100-lesson checklist](../roadmap/README.md). For each lesson, explain the goal, try the task, keep a reproducible example and check the result against a failure case. A first pass through a lesson may take 2–4 hours. You can spread a lesson across several sessions.

After SQL, explain grain, joins and missing values. After modeling, identify facts and historical attributes. After ingestion, distinguish retries from conflicting data. After fintech, explain balance, settlement and closing dates. After AI, identify how to verify outputs and limit data access.

The [practice guide](../practice/README.md) has four exercises per module. The [eight scenario labs](../challenges/README.md) include a SQL bug hunt and SQLite recovery. Finish with a [capstone](../projects/README.md).

When stuck, reduce the input to two events and calculate your answer by hand. Find the first difference in parsing, joins, filters, aggregation or publication. See the [glossary](GLOSSARY.md), [SQL patterns](SQL_PATTERNS.md) and [FAQ](FAQ.md). Use only synthetic data when reporting a problem and include the exact command, Python version, expected result and actual result.
