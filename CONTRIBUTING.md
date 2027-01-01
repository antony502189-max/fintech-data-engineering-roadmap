# Contributing

A small, reproducible example is especially helpful. If a grade or total looks wrong, include the exercise ID, command, Python version, expected result and actual result. Use synthetic data only. Keep credentials, personal details, real transactions and screenshots with account information out of public issues.

[Report a bug](https://github.com/antony502189-max/fintech-data-engineering-roadmap/issues/new?template=bug.yml) · [Clarify a step](https://github.com/antony502189-max/fintech-data-engineering-roadmap/issues/new?template=learning.yml) · [Suggest a resource](https://github.com/antony502189-max/fintech-data-engineering-roadmap/issues/new?template=resource.yml) · [Security policy](SECURITY.md)

## Pick a small first change

- Explain a term from [the first investigation](labs/INVESTIGATION.md) using one event from [the fixture](fintech_lab/synthetic.py).
- Add a [practice case](practice/cases.json) with a result you calculate independently. For example, try two timestamps that describe the same UTC instant with different offsets.
- Improve a [SQL test](scripts/check_sql.py) by showing a query that currently passes with an incorrect result. Specify the row grain, currency, units, ordering and time boundaries.
- Replace a stale reference with a primary source and state which lesson and practical outcome it supports. Include the author, URL, language and format. Respect the original rights to articles, diagrams, assignments and videos.

## Submit a change

1. Fork the repository, create a branch and keep the change focused. Use English for project text, examples and comments. Keep existing identifiers and historical examples stable.
2. For a bug, reproduce it first. Add a check that fails before the fix and passes afterwards. Use Python 3.12+ and SQLite. Never run untrusted submissions.
3. Run the relevant [verification commands](docs/VALIDATION.md) from the project root. For a documentation change start with `python scripts/check_docs.py` and `python scripts/check_english.py`. If a fixture changes, check its worked example and any [browser snapshots](docs/VALIDATION.md#check-the-offline-lab).
4. Open a pull request describing the problem, expected behavior, evidence and any untested scope. Include the commands you ran. Leave local answers and databases in the ignored `work/` directory.

## Keep the lessons consistent

A new exercise needs a task, contract, starter, reference and both positive and negative cases. The first JSON example in the guide must match the first graded case. The starter should fail before the learner repairs it. Update the index and the expected collection size in the documentation checks when extending a collection.

For a new lesson, keep the title, path and order consistent with [the manifest](curriculum.json) and [the roadmap](roadmap/README.md). AI assistance is welcome. Authors remain responsible for checking facts, attribution, links, tests and privacy.
