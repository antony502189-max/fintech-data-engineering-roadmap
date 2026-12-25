-- SQLite. Work on a copy under work/. The checker supplies :cutoff in UTC.
-- Which earlier days changed because events arrived at or after the cutoff?
-- Read raw_events. Include event_time < :cutoff AND received_at >= :cutoff.
-- Return event_date (YYYY-MM-DD), currency and signed integer change in minor units.
-- Add captures, subtract fees and refunds. Sort by event_date, currency.
-- Return no rows when nothing qualifies. Keep currencies separate.
-- Replace the placeholder below with one SELECT statement.
SELECT 'TODO', 'TODO', 0;
