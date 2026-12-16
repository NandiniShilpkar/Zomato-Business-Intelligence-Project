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
    SELECT
        o."CustomerID",
        v.standardized_order_date
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit v
        ON v."OrderID" = o."OrderID"
    JOIN quality q
        ON q."CustomerID" = o."CustomerID"
    WHERE q.dates_valid = TRUE
),
counts AS (
    SELECT
        s.snapshot_date,
        COUNT(DISTINCT vo."CustomerID") FILTER (
            WHERE vo.standardized_order_date >=
                (s.snapshot_date - 90)::timestamp AT TIME ZONE 'UTC'
              AND vo.standardized_order_date <
                s.snapshot_date::timestamp AT TIME ZONE 'UTC'
        ) AS utc_count,
        COUNT(DISTINCT vo."CustomerID") FILTER (
            WHERE vo.standardized_order_date::date >=
                s.snapshot_date - 90
              AND vo.standardized_order_date::date <
                s.snapshot_date
        ) AS date_cast_count
    FROM snapshots s
    CROSS JOIN quality q
    LEFT JOIN valid_orders vo
        ON vo."CustomerID" = q."CustomerID"
    WHERE q.dates_valid = TRUE
    GROUP BY s.snapshot_date
)
SELECT
    SUM(utc_count) AS utc_eligible_snapshots,
    SUM(date_cast_count) AS date_cast_eligible_snapshots,
    SUM(date_cast_count - utc_count) AS boundary_difference
FROM counts;
"""

print(run_query(query).to_string(index=False))
