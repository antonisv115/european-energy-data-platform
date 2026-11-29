
-- daily electricity price statistics
SELECT
    (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
        AS market_day,

    ROUND(AVG(price_eur_mwh), 2) AS avg_price_eur_mwh,
    MIN(price_eur_mwh) AS min_price_eur_mwh,
    MAX(price_eur_mwh) AS max_price_eur_mwh,

    COUNT(*) AS intervals,

    COUNT(*) FILTER (
        WHERE price_eur_mwh < 0
    ) AS negative_price_intervals

FROM public.electricity_prices

WHERE bidding_zone = 'DE-LU'
  AND (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
      BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'

GROUP BY market_day
ORDER BY market_day;
