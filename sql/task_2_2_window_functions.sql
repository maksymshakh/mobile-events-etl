-- Dialect: PostgreSQL

WITH filtred AS (
	SELECT 
		app_id,
		event_id,
		event_time,
		ingested_at,
		revenue_usd
	FROM events_raw
	WHERE is_test = FALSE
),
	deduplicated_events AS (
		SELECT 
			app_id,
			event_time::date AS event_date,
			CASE 
				WHEN NULLIF(TRIM(revenue_usd), '') IS NULL
   				OR UPPER(TRIM(revenue_usd)) = 'NULL' THEN 0.0
 				ELSE REPLACE(TRIM(revenue_usd), ',', '.')::NUMERIC
			END AS revenue	
		FROM (
			SELECT 
				*, 
				ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC, md5(filtred::text)) AS rn 
			FROM filtred
		) t1
		WHERE rn = 1
),
	daily_revenue AS (
		SELECT 
			app_id,
			event_date,
			SUM(revenue) as daily_revenue
		FROM deduplicated_events
		GROUP BY app_id, event_date
)
SELECT 
	app_id,
	event_date,
	daily_revenue,
	SUM(daily_revenue) OVER (
		PARTITION BY app_id 
		ORDER BY event_date) AS running_revenue,
	ROUND(AVG(daily_revenue) OVER (
		PARTITION BY app_id 
		ORDER BY event_date 
		ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS moving_avg_7d,
		ROUND((daily_revenue - LAG(daily_revenue) OVER (PARTITION BY app_id ORDER BY event_date))
		/ NULLIF(LAG(daily_revenue) OVER (PARTITION BY app_id ORDER BY event_date), 0) * 100,2)	AS 	change_percent
FROM daily_revenue
ORDER BY app_id, event_date;
