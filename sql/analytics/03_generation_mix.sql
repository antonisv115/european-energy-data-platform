
-- monthly generation by technology
WITH generation_totals AS (
    SELECT
        technology,

        SUM(
            power_mw * interval_minutes / 60.0
        ) AS energy_mwh

    FROM public.electricity_generation

    WHERE country = 'de'
      AND (timestamp_utc AT TIME ZONE 'Europe/Berlin')::date
          BETWEEN DATE '2026-09-01' AND DATE '2026-09-30'

    GROUP BY technology
),

monthly_total AS (
    SELECT
        SUM(energy_mwh) AS total_mwh
    FROM generation_totals
)

SELECT
    g.technology,

    ROUND(g.energy_mwh, 2) AS generation_mwh,

    ROUND(
        100.0 * g.energy_mwh / NULLIF(t.total_mwh, 0),
        2
    ) AS share_pct

FROM generation_totals g
CROSS JOIN monthly_total t

ORDER BY generation_mwh DESC, g.technology;
