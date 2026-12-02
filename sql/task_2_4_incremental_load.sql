-- Dialect: PostgreSQL

CREATE TABLE IF NOT EXISTS events_clean (
    event_id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50),
    app_id VARCHAR(50),
    event_name VARCHAR(50),
    event_time TIMESTAMP,
    ingested_at TIMESTAMP,
    country VARCHAR(10),
    media_source VARCHAR(50),
    campaign VARCHAR(50),
    revenue NUMERIC,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

WITH watermark AS (
    SELECT COALESCE(MAX(ingested_at), TIMESTAMP '1970-01-01') - INTERVAL '1 day' AS since_ts
    FROM events_clean
),
new_staging_events AS (
    SELECT s.*
    FROM events_staging s
    CROSS JOIN watermark w
    WHERE s.is_test = FALSE
      AND s.ingested_at > w.since_ts
),
	deduplicated_staging AS (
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
        CASE 
            WHEN NULLIF(TRIM(revenue_usd), '') IS NULL OR UPPER(TRIM(revenue_usd)) = 'NULL' THEN 0.0
            ELSE REPLACE(TRIM(revenue_usd), ',', '.')::NUMERIC
        END AS revenue
    FROM (
        SELECT 
            *, 
            ROW_NUMBER() OVER (
                PARTITION BY event_id 
                ORDER BY ingested_at DESC, md5(new_staging_events::text)
            ) AS rn
        FROM new_staging_events
    ) t
    WHERE rn = 1
)
INSERT INTO events_clean (
    event_id, 
    user_id, 
    app_id, 
    event_name, 
    event_time, 
    ingested_at, 
    country, 
    media_source, 
    campaign, 
    revenue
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
    revenue
FROM deduplicated_staging
ON CONFLICT (event_id) DO UPDATE SET
    user_id = EXCLUDED.user_id,
    app_id = EXCLUDED.app_id,
    event_name = EXCLUDED.event_name,
    event_time = EXCLUDED.event_time,
    ingested_at = EXCLUDED.ingested_at,
    country = EXCLUDED.country,
    media_source = EXCLUDED.media_source,
    campaign = EXCLUDED.campaign,
    revenue = EXCLUDED.revenue,
    updated_at = CURRENT_TIMESTAMP
WHERE EXCLUDED.ingested_at >= events_clean.ingested_at;
