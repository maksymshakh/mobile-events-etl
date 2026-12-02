# Assumptions and decisions

## Data
- The input CSV files were not part of this repository, so I generated equivalent mock data with `python/generate_mock_data.py`.
- All timestamps (`event_time`, `ingested_at`) are UTC, as stated in the task. The Python pipeline parses them with `utc=True`, and the SQL checks compare them with `NOW() AT TIME ZONE 'UTC'`.
- SQL dialect: PostgreSQL.

## Deduplication
- The latest delivery of each `event_id` by `ingested_at` wins, so corrected revenue replaces the original value.
- Tie-break when `ingested_at` is equal: in SQL, a hash of the whole row (`md5(row::text)`); in Python, the original file order (pandas multi-column sort is stable). The main rule is the same, but the tie-break is not identical. In production I would add a technical unique key at ingestion and use it in both places.

## Cleaning
- Revenue: empty values, `NULL` and text become `0.0` and are counted in `incorrect_revenue_count`. Comma decimal separators are converted to dots.
- Country: any value that is not exactly two latin letters becomes `XX`. This checks the format, not whether the ISO code exists (`ZZ` would pass). The value `NA` (Namibia) is kept: pandas default NA parsing is disabled.
- Quarantine: rows with unparseable timestamps (`Invalid format`) and rows with too many columns (`Malformed row`). Rows with too few columns are padded with empty values and then go through the normal rules.

## Pipeline
- `--input` accepts a file or a folder; from a folder only `events*.csv` files are read, so `apps.csv` and `campaign_costs.csv` are ignored.
- `--since` selects the event dates touched by rows ingested after this date; those dates are rewritten completely. This assumes the input contains the full raw history.
- Output is written with `existing_data_behavior='delete_matching'`, so re-runs replace partitions instead of adding duplicate files.

## SQL
- Task 2.4: the staging table name is not given in the task; I used `events_staging`. The load window starts from `MAX(ingested_at)` in `events_clean` minus a 1-day overlap; `ON CONFLICT` makes re-reading safe.
- Task 2.5, check 1: `event_id` is the primary key of `events_clean`, so this check is a safety net. It is more useful on the deduplicated output before loading.

## Not implemented
- Filling calendar gaps for the 7-day moving average (task 2.2): described in ANSWERS.md, not coded.
- Atomic output writing (task 3.2): described in ANSWERS.md, not coded.
- Automated tests.
