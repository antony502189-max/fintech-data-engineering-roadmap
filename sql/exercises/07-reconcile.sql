-- SQLite. Reconcile raw_events against statement(payment_id, currency, net_minor).
-- Aggregate captures minus refunds and fees by payment_id AND currency.
-- Return all keys found on either side ordered by payment_id, currency.
-- Columns: payment_id, currency, expected_minor, actual_minor, delta_minor, status.
-- delta_minor = actual - expected. Use NULL for an absent amount or unknown delta.
-- Status: matched, amount_mismatch, missing_external, unexpected_external.
-- Replace this placeholder with a single query in your personal copy.
SELECT 'TODO', 'USD', 0, 0, 0, 'TODO';
