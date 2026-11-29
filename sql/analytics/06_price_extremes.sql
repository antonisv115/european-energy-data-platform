
-- daily electricity price ranking and trends
WITH daily_prices AS (
    SELECT
        (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
            AS market_day,

        ROUND(AVG(price_eur_mwh), 2)
            AS avg_price_eur_mwh,

        MIN(price_eur_mwh) AS min_price_eur_mwh,
        MAX(price_eur_mwh) AS max_price_eur_mwh

    FROM public.electricity_prices

    WHERE bidding_zone = 'DE-LU'
      AND (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
          BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'

    GROUP BY 1
),

price_trends AS (
    SELECT
        market_day,
        avg_price_eur_mwh,
        min_price_eur_mwh,
        max_price_eur_mwh,

        LAG(avg_price_eur_mwh) OVER (
            ORDER BY market_day
        ) AS previous_day_avg,

        RANK() OVER (
            ORDER BY avg_price_eur_mwh DESC
        ) AS price_rank

    FROM daily_prices
)

SELECT
    market_day,
    avg_price_eur_mwh,

    previous_day_avg,

    avg_price_eur_mwh - previous_day_avg
        AS daily_change_eur_mwh,

    price_rank,

    min_price_eur_mwh,
    max_price_eur_mwh

FROM price_trends

ORDER BY price_rank, market_day;
