# Contributing

Start from `main` and use a short-lived branch for one workstream. Keep data transformations and calculations outside the views. Put source-specific parsing in adapters and reusable validation in domain/services.

Install the locked environment using the README. Run these before opening a pull request:

```bash
python -m ruff check .
python -m ruff format --check .
python -m agririsk.cli validate-release
python -m pytest
```

Add meaningful checks when a change affects arithmetic, units, grain, missingness, source provenance, permissions or exports. Treat a source revision as a new immutable artifact/release. Keep synthetic fixtures labelled throughout storage, the interface and exports.

Before adding real data, record acquisition steps, hashes, source definitions and permitted reuse in the attribution manifest. Keep internal workbooks, private uploads, secrets and runtime databases outside Git. A real provider must never bypass candidate validation or explicit review.

The issue templates separate product features from data-source integration. Use the pull request template to describe the resulting behavior and validation evidence.
