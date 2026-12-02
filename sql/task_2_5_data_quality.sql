-- Dialect: PostgreSQL

--1
SELECT 
	event_id,
	COUNT(*)
FROM events_clean
GROUP BY  event_id
HAVING COUNT(*)>1;

--2
SELECT
event_id, 
revenue
FROM events_clean
WHERE revenue > 10000 OR revenue < 0;

--3
SELECT
event_id,
event_time,
ingested_at
FROM events_clean
WHERE event_time > ingested_at + INTERVAL '1 hour'
	OR event_time > (NOW() AT TIME ZONE 'UTC') + INTERVAL '1 hour';
