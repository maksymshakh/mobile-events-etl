-- Dialect: PostgreSQL

WITH filtred AS (
	SELECT 
		app_id,
		event_id,
		event_time,
		ingested_at,
		revenue_usd,
		media_source,
		campaign 
	FROM events_raw
	WHERE is_test = FALSE
),
	deduplicated_events AS (
		SELECT 
			app_id,
			campaign,
			media_source,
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
			campaign,
			event_date,
			media_source,
			SUM(revenue) AS total_revenue
		FROM deduplicated_events
		GROUP BY app_id, media_source, campaign, event_date 
),
	daily_costs AS (
		SELECT 
			app_id,
			date AS date_costs,
			campaign,
			media_source,
			SUM(cost_usd) AS total_costs
		FROM campaign_costs
		GROUP BY app_id, media_source, campaign, date_costs
)
SELECT
	COALESCE(r.app_id, c.app_id) AS app_id,
	COALESCE(r.media_source, c.media_source) AS media_source,
	COALESCE(r.campaign, c.campaign) AS campaign,
	COALESCE(r.event_date, c.date_costs) AS report_date,
	COALESCE(r.total_revenue, 0) AS total_revenue,
	COALESCE(c.total_costs, 0) AS total_costs,
	(COALESCE(r.total_revenue, 0) - COALESCE(c.total_costs, 0)) AS revenue_net,
		ROUND(
			(COALESCE(r.total_revenue, 0) 
			/ NULLIF(c.total_costs, 0) * 100)::numeric, 2) AS roas
FROM daily_revenue r
FULL OUTER JOIN daily_costs c
ON r.app_id = c.app_id
AND r.media_source = c.media_source
AND r.campaign = c.campaign
AND r.event_date = c.date_costs
ORDER BY report_date, app_id, media_source, campaign
