-- SQLite. Read raw_events and ledger_entries.
-- Return the source event_id and source currency once for each broken journal.
-- Each event needs exactly two postings, both in the source currency,
-- with a signed_minor sum of zero. Catch wholly missing pairs too.
-- Sort by event_id, currency. The intact fixture returns no rows.
-- Replace the placeholder in your personal copy with one SELECT statement.
SELECT 'TODO' AS event_id, 'TODO' AS currency;
