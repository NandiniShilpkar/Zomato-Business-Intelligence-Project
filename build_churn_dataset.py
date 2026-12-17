
from pathlib import Path

import pandas as pd

from streamlit_app.utils.database import run_query
from src.config import PROJECT_ROOT


QUERY = r"""
WITH order_dates AS (
    SELECT
        o."OrderID" AS order_id,
        o."CustomerID" AS customer_id,
        o."RestaurantID" AS restaurant_id,
        v.standardized_order_date AS order_date
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit v
        ON o."OrderID" = v."OrderID"
),

eligible_customers AS (
    SELECT customer_id
    FROM order_dates
    GROUP BY customer_id
    HAVING COUNT(*) > 0
       AND COUNT(order_date) = COUNT(*)
),

snapshots AS (
    SELECT
        c.customer_id,
        gs.snapshot_date::date AS snapshot_date
    FROM eligible_customers c
    CROSS JOIN generate_series(
        DATE '2023-04-01',
        DATE '2024-11-01',
        INTERVAL '1 month'
    ) AS gs(snapshot_date)
),

date_bounds AS (
    SELECT MAX(order_date) AS max_order_date
    FROM order_dates
)

SELECT
    s.customer_id,
    s.snapshot_date,

    h.order_count_90d,
    (s.snapshot_date - h.last_order_date)::int
        AS days_since_last_order,

    h.previous_30_day_orders,
    h.previous_60_day_orders,
    h.active_order_days_90d,
    h.unique_restaurants_90d,

    f.future_activity_orders,

    CASE
        WHEN f.future_activity_orders = 0 THEN 1
        ELSE 0
    END AS churn_label

FROM snapshots s

CROSS JOIN date_bounds db

CROSS JOIN LATERAL (
    SELECT
        COUNT(*)::int AS order_count_90d,
        MAX(h.order_date) AS last_order_date,

        COUNT(*) FILTER (
            WHERE h.order_date >= s.snapshot_date - 30
        )::int AS previous_30_day_orders,

        COUNT(*) FILTER (
            WHERE h.order_date >= s.snapshot_date - 60
        )::int AS previous_60_day_orders,

        COUNT(DISTINCT h.order_date)::int
            AS active_order_days_90d,

        COUNT(DISTINCT h.restaurant_id)::int
            AS unique_restaurants_90d

    FROM order_dates h
    WHERE h.customer_id = s.customer_id
      AND h.order_date >= s.snapshot_date - 90
      AND h.order_date < s.snapshot_date
) h

CROSS JOIN LATERAL (
    SELECT
        COUNT(*)::int AS future_activity_orders
    FROM order_dates f
    WHERE f.customer_id = s.customer_id
      AND f.order_date >= s.snapshot_date
      AND f.order_date < s.snapshot_date + 60
) f

WHERE h.order_count_90d > 0
  AND s.snapshot_date + 59 <= db.max_order_date

ORDER BY
    s.customer_id,
    s.snapshot_date;
"""
def main():
    print("Building customer churn snapshot dataset...")

    df = run_query(QUERY)

    if df.empty:
        raise RuntimeError("No eligible churn observations were generated.")

    output_dir = PROJECT_ROOT / "data" / "processed"
    report_dir = PROJECT_ROOT / "data" / "reports"

    output_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    dataset_path = output_dir / "churn_snapshot_dataset_corrected.csv"
    report_path = report_dir / "churn_dataset_profile_corrected.csv"

    df.to_csv(dataset_path, index=False)

    profile = pd.DataFrame({
        "metric": [
            "total_observations",
            "unique_customers",
            "churn_observations",
            "active_observations",
            "churn_rate_percent",
            "first_snapshot",
            "last_snapshot",
            "feature_count",
        ],
        "value": [
            len(df),
            df["customer_id"].nunique(),
            int((df["churn_label"] == 1).sum()),
            int((df["churn_label"] == 0).sum()),
            round(df["churn_label"].mean() * 100, 2),
            str(df["snapshot_date"].min()),
            str(df["snapshot_date"].max()),
            6,
        ],
    })

    profile.to_csv(report_path, index=False)

    print("\n=== CHURN DATASET SUMMARY ===")
    print(profile.to_string(index=False))

    print("\n=== LABEL DISTRIBUTION ===")
    print(df["churn_label"].value_counts().sort_index())

    print("\n=== MISSING VALUES ===")
    print(df.isna().sum().to_string())

    print("\nDataset saved:", dataset_path)
    print("Profile saved:", report_path)


if __name__ == "__main__":
    main()
