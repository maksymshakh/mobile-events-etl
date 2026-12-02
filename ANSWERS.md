## TASK 2.1

If two copies of the same `event_id` have the same `ingested_at`, `ROW_NUMBER()` can pick a different copy on each run, because the database does not guarantee the order of tied rows. Adding `event_time` as a second sort key does not help: duplicates are the same event sent again, so their `event_time` is usually identical.

To make the result deterministic, I use a hash of the whole row as the last sort key: `ORDER BY ingested_at DESC, md5(filtred::text)`. If two rows differ in any column, they get different hashes and always sort in the same order. If the hashes are equal, the rows are identical, so it does not matter which one we keep.

In production I would prefer a technical unique key added at ingestion (for example, a load sequence number or source file + line number) and use it as the tie-breaker instead of a hash.


## TASK 2.2

In SQL, the `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` function counts rows, not calendar days. If there were no events on any given day, those days will not appear in the table. The problem is that SQL will take the last 7 rows, which may span 10 calendar days, and count based on them, omitting the other calendar days. This will distort the actual sales picture. 
To fix this, you need to create a series of all calendar dates from the first event to today for each application (using `generate_series`). Next, join this series with our data using a `LEFT JOIN`, and fill in the days without sales with zeros using `COALESCE(daily_revenue, 0)`. 


## TASK 2.3

I chose a `FULL OUTER JOIN` to combine all rows from both tables into a single table, regardless of whether there was revenue in the revenue table on a given date or not, and the same logic applied to the expense table.
If there were no sales on any given day, an INNER JOIN or LEFT JOIN would simply remove that day from the result, causing us to underreport expenses. Conversely, if there was revenue without advertising expenses, we would lose that revenue.
A `FULL OUTER JOIN`, combined with `COALESCE` and `NULLIF`, ensures that we retain 100% of the revenue and expense data, correctly reflecting days with 0% ROAS or purely organic revenue—when there was revenue but no advertising expenses.


## TASK 2.4

I filter by `ingested_at`, not `event_time`, because mobile events can arrive with a delay (for example, the user was offline). `ingested_at` shows when the record reached us, so every new or corrected record gets a fresh `ingested_at` and is picked up by the next run, no matter how old its `event_time` is.

The load window starts from a watermark: `MAX(ingested_at)` already present in `events_clean`, minus a 1-day overlap. I do not use `CURRENT_DATE - N days`, because if the job does not run for several days, a fixed window would skip that data forever. With a watermark, the next run automatically catches up.

The 1-day overlap covers records that land in staging slightly out of order. Re-reading them is safe: `ON CONFLICT (event_id) DO UPDATE ... WHERE EXCLUDED.ingested_at >= events_clean.ingested_at` updates existing rows instead of creating duplicates and never replaces a newer version with an older one.

The remaining risk is a manual backfill of old files with an `ingested_at` earlier than the watermark. In that case I would run a one-off reload for the affected period. Compared to a full reload, the incremental approach reads much less data on each run.

## TASK 2.5

Duplicate check: If duplicates exist, revenue metrics are compromised in subsequent stages, so the pipeline must terminate immediately.   
Revenue anomaly check: Identifies negative revenue or extreme values exceeding $10,000. I will trigger a warning for manual review.   
Event time check: Checks whether the `event_time` value lies in the future relative to `ingested_at` or the current time. Parsing must be stopped because it will disrupt the incremental loading of data.

## TASK 3.2

## TASK 3.2

The script writes each date partition with `delete_matching`: it first deletes the old files of that partition and then writes the new ones. If it dies half-way, some dates are already updated, some still have the old data, and the date being written at that moment can be empty or incomplete. Re-running the script fixes this, because the run is idempotent and rewrites the same partitions from the same input. To make it safe, I would write everything to a temporary folder first and, only after all writes succeed, move each partition into `out/events` with an atomic rename; a `_SUCCESS` marker file would tell readers that the output is complete.

## TASK 3.3

**Issues (ranked by business impact)**

1. Test events are not filtered out, so revenue is inflated. The numbers look normal, so nobody notices.
2. Duplicates of the same `event_id` are counted several times, which also inflates revenue silently.
3. Missing revenue (`NULL` or empty) is read as `NaN`, and `totals.get(key, 0) + NaN` turns the whole total for that app and media source into `NaN`. Text values like `"15,00"` make `.astype(float)` crash.
4. `row["app_id"] + "-" + row["media_source"]` raises a `TypeError` when a value is `NaN` or a number. The merged key is also ambiguous if a value contains `-`, and it does not allow analysing one dimension separately.
5. `str.startswith(day)` compares text, not dates: `NaN` in `event_time` makes the filter crash, and a time zone offset can put an event on the wrong day.
6. If there are no events for the day, the result has no `revenue` column and `sort_values` raises a `KeyError`.
7. `iterrows()` is slow on large files, and the whole CSV is read even though only a few columns are needed.

Silent errors in the numbers come first, crashes second, performance last.

**What's been fixed**
- Test events are removed using `is_test`.
- Duplicates are removed: only the latest copy of each `event_id` (by `ingested_at`) is kept.
- `event_time` is parsed with `pd.to_datetime(..., utc=True, errors="coerce")` and compared as a date, not as a string.
- Revenue: commas are replaced with dots, empty and invalid values become `0.0` via `pd.to_numeric(errors="coerce")`.
- Grouping uses separate columns with `groupby(..., dropna=False)`, so rows with a missing `media_source` are kept instead of crashing or disappearing.
- An empty day returns an empty table with the expected columns instead of an error.
- The loop is replaced with a vectorized `groupby`, and only the needed columns are read.

**Signature change**
The name and parameters stay the same: `load_daily(path, day)`. The output changed: instead of one merged `key` column, the function returns separate `app_id`, `media_source` and `revenue_usd` columns. This avoids ambiguous keys and lets analysts filter or group by each dimension.

## TASK 4.1

Each row in the fact table represents daily aggregated metrics for a specific app, media source, campaign, and country on a single calendar day.
**Fact Table:** `daily_performance`
**Grain:** One row per `date` + `app_id` + `media_source` + `campaign` + `country`.
**Measures:** `total_revenue_usd`, `total_cost_usd`, `event_count`, `impressions`, `clicks`.
**Foreign Keys:** `date_id`, `app_id`, `campaign_id`, `country_id`.

**Dimension Tables:**
- `dim_date`: `date_id`, `day_of_week`, `month`, `year`.
- `dim_app`: `app_id`, `app_name`, `platform`, `store_id`, `launched_on`.
- `dim_campaign`: `campaign_id`, `campaign_name`, `media_source`.
- `dim_country`: `country_id`. `country_code`

## TASK 4.2

I would use the Slowly Changing Dimension Type 2 approach. Instead of overwriting the campaign name, a new record is added with a new key, the date from which it is valid, and a flag indicating that it is the current key. In this case, the original campaign ID remains unchanged, and a new key is created as a system key for the new version of the name. The old record remains, but it includes the date until which it was valid. This will, of course, increase the complexity of queries, since analysts will have to add additional filtering based on whether the key is current.

## TASK 4.3

To the Marketer: idempotence is like the floor button in an elevator: no matter how many times you press it, you’ll still end up on the same floor. Similarly, a script is idempotent if you run it once or ten times—it will still produce the exact same result. 
To the engineer: A regular `INSERT INTO ... SELECT` statement simply adds new rows to the end of the table. If you run it twice, it will duplicate all the data. To fix this, you can use `UPSERT`, which will compare the data and add only new, unique records, or you can delete the entire target partition before inserting the reprocessed data.

## TASK 4.4

I would explain to the client that using mobile devices in offline mode can cause delays in data delivery. For example, if an event occurred on the device on Monday but the user was without Wi-Fi until Thursday, the data would not reach the database until Thursday.  I would reassure the client that our system automatically backfills delayed events to their actual occurrence dates and would offer an updated version of the Monday report with a note regarding the adjustment.
When an event from Monday arrives late on Thursday, the pipeline places it in the Monday folder based on the event's date, not the date it was received. After that, it simply recalculates the Monday report to include this new row.

## TASK 4.5

You should partition by `event_date`, that is, by the actual date of the event, not by when the event was inserted into the database. Analysts search for sales by transaction date. In analytics, queries regarding revenue and customer retention are generated based on the actual date.
But suppose there is a request to show data that was uploaded to the server on a specific date; this could pose a problem because an event might have occurred on one date but been uploaded to the server on another (for example, if a user was offline for two days). It is unknown on which date a specific event was uploaded to the server, so each date would have to be checked to determine when the event was uploaded. Consequently, the query becomes significantly slower. 

## TASK 5

1. Check the raw data for this `app_id`:
    - YES: Raw data exists. The issue is in the downstream transformation or cleaning.
    - NO: The app's data provider did not send the data for Sunday.

2. Check Cleaning and Quarantine:
    - YES: There were some lines, but they all got deleted during quarantine because of an incorrect format.
    - NO: Data was not dropped by validation rules.

3. Check to see if the `app_id` for this app has been deleted or changed in the reference list:
    - YES: The app has disappeared from the master table or someone has modified it, so when the tables were merged, the system simply lost its data. You need to correct the master table.
    - NO: The reference guide is fine; let's check the final database.

4. Check the final table in the database using an SQL query:
    - YES: If the data is in the database, then the problem is most likely with the BI system, on the dashboard.
    - NO: There is no “pyfxbnm” in the database; the problem lies in the pipeline partitioning.

5. Check BI dashboard dilters and settings:
    - YES: Someone messed up the filters or the formula on the dashboard. You just need to edit the filters.
    - NO: I'm assigning this task to the technical team so they can check the server logs.


