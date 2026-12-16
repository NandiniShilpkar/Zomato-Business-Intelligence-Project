SELECT
    'ORDERS' AS source_table,
    COUNT(*) AS total_records,
    COUNT(standardized_order_date) AS converted_dates,
    COUNT(*) FILTER (
        WHERE standardized_order_date IS NULL
    ) AS unconverted_dates
FROM analytics.v_orders_date_audit

UNION ALL

SELECT
    'PAYMENTS' AS source_table,
    COUNT(*) AS total_records,
    COUNT(standardized_payment_date) AS converted_dates,
    COUNT(*) FILTER (
        WHERE standardized_payment_date IS NULL
    ) AS unconverted_dates
FROM analytics.v_payments_date_audit;