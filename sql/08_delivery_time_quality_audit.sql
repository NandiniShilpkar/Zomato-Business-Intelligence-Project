
-- ============================================================
-- ZOMATO BI: DELIVERY TIME QUALITY AUDIT
-- Read-only diagnostics
-- ============================================================

-- 1. Delivery time quality by order status

SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" < 0
    ) AS negative_times,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" = 0
    ) AS zero_times,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 0
    ) AS positive_times,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" IS NULL
    ) AS missing_times,

    MIN("DeliveryTimeMinutes") AS minimum_time,
    MAX("DeliveryTimeMinutes") AS maximum_time,

    ROUND(
        AVG("DeliveryTimeMinutes") FILTER (
            WHERE "DeliveryTimeMinutes" > 0
        )::numeric, 2
    ) AS average_positive_time

FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";


-- 2. Sample of negative delivery time records

SELECT
    "OrderID",
    "OrderStatus",
    "DeliveryTimeMinutes",
    "OrderDate",
    "OrderTime"
FROM analytics.orders
WHERE "DeliveryTimeMinutes" < 0
ORDER BY "DeliveryTimeMinutes"
LIMIT 50;


-- 3. Positive delivery time distribution

SELECT
    COUNT(*) AS positive_delivery_records,

    MIN("DeliveryTimeMinutes") AS minimum_minutes,

    PERCENTILE_CONT(0.25)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS q1_minutes,

    PERCENTILE_CONT(0.50)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS median_minutes,

    PERCENTILE_CONT(0.75)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS q3_minutes,

    PERCENTILE_CONT(0.95)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS p95_minutes,

    MAX("DeliveryTimeMinutes") AS maximum_minutes

FROM analytics.orders
WHERE "DeliveryTimeMinutes" > 0;


-- 4. Restaurant relationship coverage

SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE r."RestaurantID" IS NOT NULL
    ) AS matched_restaurant_orders,

    COUNT(*) FILTER (
        WHERE r."RestaurantID" IS NULL
    ) AS unmatched_restaurant_orders

FROM analytics.orders o
LEFT JOIN analytics.restaurants r
    ON o."RestaurantID" = r."RestaurantID";


-- 5. Customer relationship coverage

SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE c."CustomerID" IS NOT NULL
    ) AS matched_customer_orders,

    COUNT(*) FILTER (
        WHERE c."CustomerID" IS NULL
    ) AS unmatched_customer_orders

FROM analytics.orders o
LEFT JOIN analytics.customers c
    ON o."CustomerID" = c."CustomerID";
