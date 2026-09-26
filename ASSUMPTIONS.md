Here are a few practical decisions and assumptions I made while working through the task:

- Handling Late Data (Task 2.4): I went with an incremental update approach (`UPDATE SET`). This prevents creating duplicate records when corrected data arrives late and ensures old revenue values get properly updated.
- Bad Revenue Values (Task 3.1): If the revenue field contained text, empty values, or `NULL`, I converted them to `0.0` and counted them in the pipeline metrics instead of sending the whole row to quarantine.
- If two identical events had the exact same `ingested_at` timestamp, I used `event_id` as a second sorting step so the deduplication result is always consistent and repeatable.
- Partitioning is done strictly by `event_date` because that's how analytics queries will read the data. The `ingested_at` field is only used to filter new records coming in.
- Only rows with completely broken timestamps (that couldn't be parsed into valid dates) are routed to quarantine.