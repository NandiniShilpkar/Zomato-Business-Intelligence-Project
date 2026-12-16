
-- ============================================================
-- ZOMATO BI: DELIVERY TIME INVESTIGATION
-- Read-only analysis; no source data modification.
-- ============================================================

-- 1. Negative delivery time distribution

SELECT
    "DeliveryTimeMinutes",
    COUNT(*) AS record_count
FROM analytics.orders
WHERE "DeliveryTimeMinutes" < 0
GROUP BY "DeliveryTimeMinutes"
ORDER BY "DeliveryTimeMinutes";


-- 2. Negative delivery times by order status

SELECT
    "OrderStatus",
    COUNT(*) AS negative_records,
    MIN("DeliveryTimeMinutes") AS minimum_minutes,
    MAX("DeliveryTimeMinutes") AS maximum_minutes,
    ROUND(AVG("DeliveryTimeMinutes")::numeric, 2)
        AS average_negative_minutes
FROM analytics.orders
WHERE "DeliveryTimeMinutes" < 0
GROUP BY "OrderStatus"
ORDER BY negative_records DESC;


-- 3. Investigate unusually high positive delivery times
-- P95 is calculated from positive records dynamically.

WITH threshold AS (
    SELECT
        PERCENTILE_CONT(0.95)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS p95_minutes
    FROM analytics.orders
    WHERE "DeliveryTimeMinutes" > 0
)
SELECT
    o."OrderID",
    o."OrderStatus",
    o."DeliveryTimeMinutes",
    o."RestaurantID",
    o."CustomerID",
    o."DeliveryPartnerID",
    t.p95_minutes
FROM analytics.orders o
CROSS JOIN threshold t
WHERE o."DeliveryTimeMinutes" > t.p95_minutes
ORDER BY o."DeliveryTimeMinutes" DESC
LIMIT 50;


-- 4. Delivery time statistics for potentially completed orders

SELECT
    "OrderStatus",
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 0
    ) AS positive_time_records,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" < 0
    ) AS negative_time_records,
    ROUND(
        AVG("DeliveryTimeMinutes") FILTER (
            WHERE "DeliveryTimeMinutes" > 0
        )::numeric, 2
    ) AS average_positive_minutes,
    PERCENTILE_CONT(0.50)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) FILTER (
            WHERE "DeliveryTimeMinutes" > 0
        ) AS median_positive_minutes
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";


-- 5. Delivery partner relationship coverage

SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE dp."DeliveryPartnerID" IS NOT NULL
    ) AS matched_delivery_partners,
    COUNT(*) FILTER (
        WHERE dp."DeliveryPartnerID" IS NULL
    ) AS unmatched_delivery_partners
FROM analytics.orders o
LEFT JOIN analytics.delivery_partners dp
    ON o."DeliveryPartnerID" = dp."DeliveryPartnerID";


-- 6. Delivery time availability by order status

SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,
    COUNT("DeliveryPartnerID") AS records_with_partner_id,
    COUNT("DeliveryTimeMinutes") AS records_with_delivery_time,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 0
          AND "DeliveryPartnerID" IS NOT NULL
    ) AS positive_time_with_partner
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";
