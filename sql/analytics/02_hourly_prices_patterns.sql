
-- average electricity prices by local hour
SELECT
    EXTRACT(
        HOUR FROM
        (timestamp_utc AT TIME ZONE 'Europe/Berlin')
    )::INT AS hour_local,

    ROUND(AVG(price_eur_mwh), 2) AS avg_price_eur_mwh,
    MIN(price_eur_mwh) AS min_price_eur_mwh,
    MAX(price_eur_mwh) AS max_price_eur_mwh,

    COUNT(*) AS intervals

FROM public.electricity_prices

WHERE bidding_zone = 'DE-LU'
  AND (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
      BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'

GROUP BY hour_local
ORDER BY hour_local;
