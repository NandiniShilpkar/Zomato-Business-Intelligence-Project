from streamlit_app.utils.database import run_query

query = """
WITH quality AS (
    SELECT
        o."CustomerID",
        BOOL_AND(v.standardized_order_date IS NOT NULL) AS dates_valid
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit v
        ON v."OrderID" = o."OrderID"
    GROUP BY o."CustomerID"
)
SELECT
    COUNT(*) AS customers_with_all_valid_dates,
    COUNT(*) * 20 AS expected_customer_snapshots
FROM quality
WHERE dates_valid = TRUE;
"""

print(run_query(query).to_string(index=False))