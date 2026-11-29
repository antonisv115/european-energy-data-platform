
-- daily renewable generation share
WITH interval_energy AS (
    SELECT
        (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
            AS market_day,

        technology,

        power_mw * interval_minutes / 60.0
            AS energy_mwh

    FROM public.electricity_generation

    WHERE country = 'de'
      AND (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
          BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'
),

daily_generation AS (
    SELECT
        market_day,

        SUM(energy_mwh) AS total_mwh,

        COALESCE(
            SUM(energy_mwh) FILTER (
                WHERE technology IN (
                    'solar',
                    'wind_onshore',
                    'wind_offshore',
                    'biomass',
                    'geothermal',
                    'hydro_run_of_river',
                    'hydro_water_reservoir'
                )
            ),
            0
        ) AS renewable_mwh

    FROM interval_energy

    GROUP BY market_day
)

SELECT
    market_day,

    ROUND(renewable_mwh, 2) AS renewable_mwh,
    ROUND(total_mwh, 2) AS total_mwh,

    ROUND(
        100.0 * renewable_mwh / NULLIF(total_mwh, 0),
        2
    ) AS renewable_share_pct

FROM daily_generation

ORDER BY market_day;
