
-- ============================================================
-- ZOMATO BUSINESS INTELLIGENCE
-- 07: ORDER PERFORMANCE ANALYTICS
-- ============================================================

-- 1. MONTHLY ORDER TRENDS
-- Uses validated order dates only.

SELECT
    DATE_TRUNC('month', standardized_order_date)::date AS order_month,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE o."OrderStatus" = 'Delivered'
    ) AS delivered_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE o."OrderStatus" = 'Delivered'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS delivered_percentage
FROM analytics.v_orders_date_audit v
JOIN analytics.orders o
    ON v."OrderID" = o."OrderID"
WHERE standardized_order_date IS NOT NULL
GROUP BY 1
ORDER BY 1;


-- 2. CITY-WISE ORDER PERFORMANCE

SELECT
    r."City",
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE o."OrderStatus" = 'Delivered'
    ) AS delivered_orders,
    ROUND(AVG(o."FinalAmount")::numeric, 2) AS average_order_value,
    ROUND(AVG(o."DeliveryTimeMinutes")::numeric, 2)
        AS average_delivery_minutes
FROM analytics.orders o
JOIN analytics.restaurants r
    ON o."RestaurantID" = r."RestaurantID"
GROUP BY r."City"
ORDER BY total_orders DESC;


-- 3. RESTAURANT PERFORMANCE

SELECT
    r."RestaurantID",
    r."RestaurantName",
    r."City",
    COUNT(o."OrderID") AS total_orders,
    COUNT(*) FILTER (
        WHERE o."OrderStatus" = 'Delivered'
    ) AS delivered_orders,
    ROUND(AVG(o."FinalAmount")::numeric, 2) AS average_order_value,
    ROUND(AVG(o."DeliveryTimeMinutes")::numeric, 2)
        AS average_delivery_minutes
FROM analytics.restaurants r
JOIN analytics.orders o
    ON r."RestaurantID" = o."RestaurantID"
GROUP BY
    r."RestaurantID",
    r."RestaurantName",
    r."City"
ORDER BY total_orders DESC
LIMIT 20;


-- 4. ORDER STATUS ANALYSIS

SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF(SUM(COUNT(*)) OVER (), 0), 2
    ) AS order_percentage,
    ROUND(AVG("FinalAmount")::numeric, 2)
        AS average_recorded_amount
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY total_orders DESC;


-- 5. DELIVERY PERFORMANCE

SELECT
    "OrderStatus",
    COUNT(*) AS total_orders,
    COUNT("DeliveryTimeMinutes") AS records_with_delivery_time,
    ROUND(
        AVG("DeliveryTimeMinutes")::numeric, 2
    ) AS average_delivery_minutes,
    MIN("DeliveryTimeMinutes") AS minimum_delivery_minutes,
    MAX("DeliveryTimeMinutes") AS maximum_delivery_minutes
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY total_orders DESC;


-- 6. DATA QUALITY CHECK FOR ORDER DATE ANALYSIS

SELECT
    COUNT(*) AS total_order_records,
    COUNT(standardized_order_date) AS valid_standardized_dates,
    COUNT(*) FILTER (
        WHERE standardized_order_date IS NULL
    ) AS ambiguous_or_unconverted_dates
FROM analytics.v_orders_date_audit;
