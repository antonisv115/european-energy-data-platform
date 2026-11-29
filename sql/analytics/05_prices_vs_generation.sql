
-- electricity prices vs renewable generation
WITH generation_intervals AS (
    SELECT
        timestamp_utc,

        SUM(
            power_mw * interval_minutes / 60.0
        ) AS total_mwh,

        SUM(
            power_mw * interval_minutes / 60.0
        ) FILTER (
            WHERE technology IN (
                'solar',
                'wind_onshore',
                'wind_offshore',
                'biomass',
                'geothermal',
                'hydro_run_of_river',
                'hydro_water_reservoir'
            )
        ) AS renewable_mwh

    FROM public.electricity_generation

    WHERE country = 'de'
      AND (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
          BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'

    GROUP BY timestamp_utc
),

price_generation AS (
    SELECT
        p.timestamp_utc,
        p.price_eur_mwh,

        100.0 * g.renewable_mwh /
            NULLIF(g.total_mwh, 0) AS renewable_share_pct

    FROM public.electricity_prices p

    INNER JOIN generation_intervals g
        ON p.timestamp_utc = g.timestamp_utc

    WHERE p.bidding_zone = 'DE-LU'
      AND (p.timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
          BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'
),

ranked_intervals AS (
    SELECT
        price_eur_mwh,
        renewable_share_pct,

        NTILE(4) OVER (
            ORDER BY renewable_share_pct
        ) AS renewable_quartile

    FROM price_generation

    WHERE renewable_share_pct IS NOT NULL
),

overall_correlation AS (
    SELECT
        CORR(
            price_eur_mwh::DOUBLE PRECISION,
            renewable_share_pct::DOUBLE PRECISION
        ) AS correlation

    FROM price_generation
)

SELECT
    r.renewable_quartile,

    COUNT(*) AS intervals,

    ROUND(AVG(r.renewable_share_pct), 2)
        AS avg_renewable_share_pct,

    ROUND(AVG(r.price_eur_mwh), 2)
        AS avg_price_eur_mwh,

    ROUND(c.correlation::NUMERIC, 3)
        AS overall_correlation

FROM ranked_intervals r
CROSS JOIN overall_correlation c

GROUP BY r.renewable_quartile, c.correlation
ORDER BY r.renewable_quartile;
