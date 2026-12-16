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
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS order_percentage
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY total_orders DESC;

-- 3. Financial analysis by order status
SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,
    COUNT("FinalAmount") AS valid_amounts,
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

-- 5. Date range
SELECT
    MIN(TO_DATE("OrderDate", 'DD/MM/YYYY')) AS first_order_date,
    MAX(TO_DATE("OrderDate", 'DD/MM/YYYY')) AS last_order_date
FROM analytics.orders
WHERE "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$';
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

-- 5. Date range
SELECT
    MIN(TO_DATE("OrderDate", 'DD/MM/YYYY')) AS first_order_date,
    MAX(TO_DATE("OrderDate", 'DD/MM/YYYY')) AS last_order_date
FROM analytics.orders
WHERE "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$';
-- 6. Inspect date format patterns
SELECT
    CASE
        WHEN "OrderDate" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
            THEN 'YYYY-MM-DD'

        WHEN "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
            THEN 'SLASH DATE - AMBIGUOUS'

        WHEN "OrderDate" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
            THEN 'DASH DATE - AMBIGUOUS'

        ELSE 'OTHER FORMAT'
    END AS date_pattern,
    COUNT(*) AS total_records,
    MIN("OrderDate") AS sample_min,
    MAX("OrderDate") AS sample_max
FROM analytics.orders
GROUP BY date_pattern
ORDER BY total_records DESC;


-- 7. Inspect sample dates
SELECT DISTINCT "OrderDate"
FROM analytics.orders
ORDER BY "OrderDate"
LIMIT 40;
-- 8. Check slash dates: DD/MM/YYYY vs MM/DD/YYYY
SELECT
    COUNT(*) FILTER (
        WHERE SPLIT_PART("OrderDate", '/', 1)::int > 12
    ) AS definitely_dd_mm,

    COUNT(*) FILTER (
        WHERE SPLIT_PART("OrderDate", '/', 2)::int > 12
    ) AS definitely_mm_dd,

    COUNT(*) FILTER (
        WHERE SPLIT_PART("OrderDate", '/', 1)::int <= 12
        AND SPLIT_PART("OrderDate", '/', 2)::int <= 12
    ) AS ambiguous_dates

FROM analytics.orders
WHERE "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$';


-- 9. Check dash dates
SELECT
    COUNT(*) FILTER (
        WHERE SPLIT_PART("OrderDate", '-', 1)::int > 12
    ) AS definitely_dd_mm,

    COUNT(*) FILTER (
        WHERE SPLIT_PART("OrderDate", '-', 2)::int > 12
    ) AS definitely_mm_dd,

    COUNT(*) FILTER (
        WHERE SPLIT_PART("OrderDate", '-', 1)::int <= 12
        AND SPLIT_PART("OrderDate", '-', 2)::int <= 12
    ) AS ambiguous_dates

FROM analytics.orders
WHERE "OrderDate" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$';