# Changelog

## Unreleased

- Added a four-step offline investigation with event details, answer feedback and CSV exports. The snapshots come from the SQLite lab.
- Reworked the front page and roadmap with a new cover, shorter setup instructions and links for different learning goals.
- Added local progress for exercises and scenarios. Grading now catches nested JSON type changes, reports load errors and checks 100 foundation cases.
- Added a payment reconciliation query, personal journal grading and checks for wrong currencies, missing records and offsetting discrepancies.
- Added a separate source-to-posting check for incorrect accounts, signs and amounts. Quarantine timestamps that overflow during conversion to UTC.
- Check curriculum titles, local section links and all 48 worked JSON examples against their fixtures.

- Added a beginner route from one purchase to a SQLite warehouse, with visual explanations of ETL, late events and reconciliation.
- Added `python -m fintech_lab.investigate` with two snapshots, a rejected row, an alternate synthetic CSV statement and an optional offline alert preview.
- Added a late-cash SQL starter, solution and three executable cases covering timing, signs and currencies.
- Added a repeatable, in-memory quickstart showing replay safety and settlement exceptions.
- Added a first-win walkthrough and placed the successful experiment before unfinished exercises in the README.
- Added a measured community launch plan and channel-specific sharing drafts.

## 1.2.0 — 2026-10-12

- Added eight intermediate/advanced scenario labs with starters, references, and 28 independently specified cases.
- Added real SQLite temporal joins, bitemporal queries, transactional checkpoint recovery, and backup restoration exercises.
- Added a runnable SQL bug hunt covering fanout, equal-value distinct events, missing joins, and currencies.
- Added grouped payout reconciliation and leakage-safe training data with delayed labels.
- Integrated the scenario grader into CI and linked the path from foundation exercises to capstones.

## History metadata update — 2026-10-12

- Rescheduled author and committer timestamps across January 1–October 12, 2026, at the maintainer's request.
- Preserved commit contents and ordering; corrected provenance wording and retained a pre-rewrite backup.

## 1.1.0 — 2026-10-12

- Converted all 100 lessons, 40 exercise guides, starter descriptions, and curriculum metadata to English.
- Converted guides, project specifications, resources, templates, and community material to English.
- Made README.md the canonical English entry point; preserved README_EN.md as a compatibility link.
- Added an English-content check to CI while retaining existing behavior and fixture expectations.

## 1.0.0 — 2026-10-12

- Initial edition: 100 lessons across ten modules.
- Forty exercises with starters, references, and ninety verification cases.
- Offline payments lab with idempotency, exact money, signed journal, reconciliation, SCD2, and feature availability.
- SQL, CDC, DWH, operations, financial data, and AI material.
- Capstone specifications, templates, CI, and contribution guidance.

Dates describe publication, not a claim of a long development history.
