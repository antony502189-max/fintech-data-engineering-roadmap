-- Aggregate before joining so multiple events never multiply statement amounts.
WITH expected AS (
    SELECT payment_id, currency,
           SUM(CASE WHEN kind = 'captured' THEN amount_minor
                    ELSE -amount_minor END) AS net_minor
    FROM raw_events
    GROUP BY payment_id, currency
), all_keys AS (
    SELECT payment_id, currency FROM expected
    UNION
    SELECT payment_id, currency FROM statement
)
SELECT k.payment_id, k.currency,
       e.net_minor AS expected_minor,
       s.net_minor AS actual_minor,
       s.net_minor - e.net_minor AS delta_minor,
       CASE
           WHEN e.payment_id IS NULL THEN 'unexpected_external'
           WHEN s.payment_id IS NULL THEN 'missing_external'
           WHEN e.net_minor = s.net_minor THEN 'matched'
           ELSE 'amount_mismatch'
       END AS status
FROM all_keys AS k
LEFT JOIN expected AS e USING (payment_id, currency)
LEFT JOIN statement AS s USING (payment_id, currency)
ORDER BY k.payment_id, k.currency;
