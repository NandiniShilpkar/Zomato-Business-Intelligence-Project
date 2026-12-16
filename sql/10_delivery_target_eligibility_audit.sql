
-- ============================================================
-- ZOMATO BI: DELIVERY TIME ML TARGET ELIGIBILITY AUDIT
-- Read-only analysis. No source data modification.
-- ============================================================

-- 1. Candidate eligibility by order status

SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 0
    ) AS positive_target_records,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" < 0
    ) AS negative_target_records,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" = 0
    ) AS zero_target_records,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" IS NULL
    ) AS missing_target_records,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 67
    ) AS above_p95_records

FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";


-- 2. Candidate completed-delivery cohort

SELECT
    COUNT(*) AS candidate_records,

    COUNT(*) FILTER (
        WHERE "OrderStatus" = 'Delivered'
    ) AS delivered_records,

    COUNT(*) FILTER (
        WHERE "OrderStatus" = 'Delivered Late'
    ) AS delivered_late_records,

    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 67
    ) AS above_p95_records,

    MIN("DeliveryTimeMinutes") AS minimum_minutes,

    PERCENTILE_CONT(0.50)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS median_minutes,

    PERCENTILE_CONT(0.95)
        WITHIN GROUP (
            ORDER BY "DeliveryTimeMinutes"
        ) AS p95_minutes,

    MAX("DeliveryTimeMinutes") AS maximum_minutes

FROM analytics.orders
WHERE "OrderStatus" IN (
    'Delivered',
    'Delivered Late'
)
AND "DeliveryTimeMinutes" > 0;


-- 3. Candidate records by delivery time bands

SELECT
    CASE
        WHEN "DeliveryTimeMinutes" <= 20 THEN '01. Up to 20 min'
        WHEN "DeliveryTimeMinutes" <= 30 THEN '02. 21-30 min'
        WHEN "DeliveryTimeMinutes" <= 45 THEN '03. 31-45 min'
        WHEN "DeliveryTimeMinutes" <= 60 THEN '04. 46-60 min'
        WHEN "DeliveryTimeMinutes" <= 67 THEN '05. 61-67 min'
        ELSE '06. Above 67 min'
    END AS delivery_time_band,

    COUNT(*) AS record_count

FROM analytics.orders
WHERE "OrderStatus" IN (
    'Delivered',
    'Delivered Late'
)
AND "DeliveryTimeMinutes" > 0

GROUP BY 1
ORDER BY 1;


-- 4. High delivery time review by order status

SELECT
    "OrderStatus",
    COUNT(*) AS records_above_67_minutes,
    MIN("DeliveryTimeMinutes") AS minimum_minutes,
    MAX("DeliveryTimeMinutes") AS maximum_minutes,
    ROUND(
        AVG("DeliveryTimeMinutes")::numeric, 2
    ) AS average_minutes

FROM analytics.orders
WHERE "DeliveryTimeMinutes" > 67
GROUP BY "OrderStatus"
ORDER BY records_above_67_minutes DESC;


-- 5. Candidate cohort relationship completeness

SELECT
    COUNT(*) AS candidate_records,

    COUNT(*) FILTER (
        WHERE r."RestaurantID" IS NOT NULL
    ) AS matched_restaurants,

    COUNT(*) FILTER (
        WHERE c."CustomerID" IS NOT NULL
    ) AS matched_customers,

    COUNT(*) FILTER (
        WHERE dp."DeliveryPartnerID" IS NOT NULL
    ) AS matched_delivery_partners

FROM analytics.orders o

LEFT JOIN analytics.restaurants r
    ON o."RestaurantID" = r."RestaurantID"

LEFT JOIN analytics.customers c
    ON o."CustomerID" = c."CustomerID"

LEFT JOIN analytics.delivery_partners dp
    ON o."DeliveryPartnerID" = dp."DeliveryPartnerID"

WHERE o."OrderStatus" IN (
    'Delivered',
    'Delivered Late'
)
AND o."DeliveryTimeMinutes" > 0;
