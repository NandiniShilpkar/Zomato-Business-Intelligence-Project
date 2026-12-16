-- =====================================================
-- ZOMATO BUSINESS INTELLIGENCE
-- 01: BUSINESS KPI ANALYSIS
-- =====================================================

-- 1. Overall order KPIs
SELECT
    COUNT(*) AS total_orders,
    COUNT("FinalAmount") AS valid_amounts,
    COUNT(*) - COUNT("FinalAmount") AS missing_amounts,
    ROUND(SUM("FinalAmount")::numeric, 2) AS total_recorded_amount,
    ROUND(AVG("FinalAmount")::numeric, 2) AS average_order_amount
FROM analytics.orders;


-- 2. Order status distribution
SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS order_percentage
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY total_orders DESC;


-- 3. Financial analysis by order status
SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,
    COUNT("FinalAmount") AS valid_amounts,
    COUNT(*) - COUNT("FinalAmount") AS missing_amounts,
    ROUND(SUM("FinalAmount")::numeric, 2) AS recorded_amount,
    ROUND(AVG("FinalAmount")::numeric, 2) AS average_amount
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY recorded_amount DESC NULLS LAST;


-- 4. Validate OrderDate format
SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
    ) AS dd_mm_yyyy_records,
    COUNT(*) FILTER (
        WHERE "OrderDate" IS NULL
    ) AS missing_dates,
    COUNT(*) FILTER (
        WHERE "OrderDate" IS NOT NULL
        AND "OrderDate" !~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
    ) AS other_formats
FROM analytics.orders;


-- 5. Order date range (DD/MM/YYYY format)
SELECT
    MIN(TO_DATE("OrderDate", 'DD/MM/YYYY')) AS first_order_date,
    MAX(TO_DATE("OrderDate", 'DD/MM/YYYY')) AS last_order_date
FROM analytics.orders
WHERE "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$';