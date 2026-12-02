# Mobile Events ETL

A small data pipeline for mobile analytics events, built with Python (pandas) and PostgreSQL.
It cleans raw event deliveries, removes duplicates and test traffic, keeps bad rows in quarantine,
writes partitioned Parquet output and loads data incrementally into a clean table.

The project is based on a take-home assignment for a Trainee Data Engineer role. After submission
I reviewed the code, fixed the bugs I found and documented every decision.

## What it does

- **Deduplication:** keeps the latest delivery of each `event_id` (by `ingested_at`), so corrected revenue wins.
- **Cleaning:** drops test traffic, parses revenue (`''`, `NULL`, comma decimals), normalises country codes to two letters (`XX` for unknown), parses timestamps as UTC.
- **Quarantine:** rows with broken timestamps or a wrong number of columns are saved separately, not dropped.
- **Idempotent output:** Parquet partitioned by event date; re-running over the same period gives the same result.
- **Incremental load (SQL):** upsert from staging with a watermark on `ingested_at`, safe to re-run.
- **Data quality checks (SQL):** duplicates, revenue anomalies, timestamps in the future.

## Project structure

```
python/
  generate_mock_data.py   # creates sample CSV files in data/
  pipeline/
    cleaning.py           # reading, cleaning, deduplication, quarantine
    run.py                # CLI: writes Parquet + quarantine, prints a summary
  refactor_code.py        # code review task: rewritten load_daily()
sql/                      # PostgreSQL, one file per task (2.1–2.5)
ANSWERS.md                # explanations and design answers
ASSUMPTIONS.md            # decisions, assumptions, known limitations
AI_USAGE.md               # how AI tools were used
```

## How to run

Requires Python 3.10+.

```bash
python3 -m venv venv
source venv/bin/activate
pip install pandas pyarrow

cd python
python generate_mock_data.py
python -m pipeline.run --input data/ --output out/ --since 2026-01-01
```

Example output:

```
rows_in: 10, rows_out: 8, duplicates_removed: 1, rows_in_quarantine: 0
```

`--input` accepts a single CSV file or a folder (all `events*.csv` files are read).
`--since` is optional: only event dates touched by rows ingested after this date are rewritten.

## Key decisions

- Filter new rows by `ingested_at`, not `event_time`: late mobile events still get picked up.
- Watermark instead of a fixed `CURRENT_DATE - N days` window: missed runs catch up automatically.
- Deterministic deduplication: a row hash is used as the last tie-breaker in SQL.
- Country validation by format (two latin letters) instead of a list of bad values.

Details for each task are in [ANSWERS.md](ANSWERS.md), limitations in [ASSUMPTIONS.md](ASSUMPTIONS.md).
