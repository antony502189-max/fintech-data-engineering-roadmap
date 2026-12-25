-- SQLite. A delivery can revise the day on which the event happened.
SELECT substr(event_time, 1, 10) AS event_date,
       currency,
       SUM(CASE WHEN kind = 'captured' THEN amount_minor
                ELSE -amount_minor END) AS change_minor
FROM raw_events
WHERE event_time < :cutoff AND received_at >= :cutoff
GROUP BY substr(event_time, 1, 10), currency
ORDER BY event_date, currency;
