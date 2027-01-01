-- Start with the source so even a missing pair has a row.
SELECT r.event_id, r.currency
FROM raw_events AS r
LEFT JOIN ledger_entries AS l ON l.event_id = r.event_id
GROUP BY r.event_id, r.currency
HAVING COUNT(l.account) <> 2
    OR SUM(l.signed_minor) <> 0
    OR MIN(l.currency) <> r.currency
    OR MAX(l.currency) <> r.currency
ORDER BY r.event_id, r.currency;
