-- Dialect: PostgreSQL

WITH filtred AS (
	SELECT *
	FROM events_raw
	WHERE is_test = FALSE
),
    rank_events AS (
        SELECT 
            *,
            ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC, md5(filtred::text)) AS rn
        FROM filtred
)
SELECT 
	event_id,
    user_id,
    app_id,
    event_name,
    event_time,
    ingested_at,
    country,
    media_source,
    campaign,
    revenue_usd,
    is_test
FROM rank_events
WHERE rn = 1;
