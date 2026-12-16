
from streamlit_app.utils.database import run_query

query = """
WITH snapshots AS (
    SELECT generate_series(
        DATE '2023-04-01',
        DATE '2024-11-01',
        INTERVAL '1 month'
    )::date AS snapshot_date
),
quality AS (
    SELECT
        o."CustomerID",
        BOOL_AND(v.standardized_order_date IS NOT NULL) AS dates_valid
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit v
        ON v."OrderID" = o."OrderID"
    GROUP BY o."CustomerID"
),
valid_orders AS (
    SELECT DISTINCT
        o."CustomerID",
        v.standardized_order_date::date AS order_date
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit v
        ON v."OrderID" = o."OrderID"
    JOIN quality q
        ON q."CustomerID" = o."CustomerID"
    WHERE q.dates_valid = TRUE
),
snapshot_gaps AS (
    SELECT
        s.snapshot_date,
        c."CustomerID",
        COUNT(d.order_date) AS order_days,
        AVG((d.order_date - d.previous_date)::numeric) AS avg_gap_days
    FROM snapshots s
    CROSS JOIN (
        SELECT DISTINCT "CustomerID" FROM valid_orders
    ) c
    LEFT JOIN LATERAL (
        SELECT
            order_date,
            LAG(order_date) OVER (ORDER BY order_date) AS previous_date
        FROM valid_orders v
        WHERE v."CustomerID" = c."CustomerID"
          AND v.order_date >= s.snapshot_date - 90
          AND v.order_date < s.snapshot_date
    ) d ON TRUE
    GROUP BY s.snapshot_date, c."CustomerID"
)
SELECT
    COUNT(*) FILTER (WHERE order_days >= 2) AS snapshots_with_gaps,
    COUNT(*) FILTER (WHERE order_days = 1) AS snapshots_with_one_order_day,
    COUNT(*) FILTER (WHERE order_days > 0) AS eligible_snapshots,
    ROUND(
        AVG(avg_gap_days) FILTER (WHERE order_days >= 2)::numeric, 2
    ) AS average_gap_days,
    PERCENTILE_CONT(0.5) WITHIN GROUP (
        ORDER BY avg_gap_days
    ) FILTER (WHERE order_days >= 2) AS median_gap_days
FROM snapshot_gaps;
"""

print(run_query(query).to_string(index=False))