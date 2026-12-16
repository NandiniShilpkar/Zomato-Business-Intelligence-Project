
\echo '1. RESTAURANT KEY UNIQUENESS'

SELECT
    COUNT(*) AS restaurant_rows,
    COUNT(DISTINCT "RestaurantID") AS distinct_restaurant_ids,
    COUNT(*) - COUNT(DISTINCT "RestaurantID") AS duplicate_key_rows
FROM analytics.restaurants;


\echo '2. DUPLICATE RESTAURANT IDS'

SELECT
    "RestaurantID",
    COUNT(*) AS records
FROM analytics.restaurants
GROUP BY "RestaurantID"
HAVING COUNT(*) > 1
ORDER BY records DESC
LIMIT 20;


\echo '3. ORDER DATE VIEW KEY UNIQUENESS'

SELECT
    COUNT(*) AS view_rows,
    COUNT(DISTINCT "OrderID") AS distinct_order_ids,
    COUNT(*) - COUNT(DISTINCT "OrderID") AS duplicate_order_rows
FROM analytics.v_orders_date_audit;


\echo '4. CANDIDATE COHORT COUNTS'

SELECT
    COUNT(*) AS candidate_rows,
    COUNT(DISTINCT "OrderID") AS distinct_candidate_orders,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 0
    ) AS positive_target_rows
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 0;


\echo '5. DATE AND TIME VALIDATION COUNTS'

SELECT
    COUNT(*) AS candidate_orders,
    COUNT(*) FILTER (
        WHERE a.standardized_order_date IS NOT NULL
    ) AS validated_dates,
    COUNT(*) FILTER (
        WHERE a.standardized_order_date IS NOT NULL
          AND o."OrderTime" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
    ) AS validated_dates_and_times
FROM analytics.orders o
JOIN analytics.v_orders_date_audit a
    ON a."OrderID" = o."OrderID"
WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
  AND o."DeliveryTimeMinutes" > 0;


\echo '6. RESTAURANT JOIN CARDINALITY'

SELECT
    COUNT(*) AS joined_rows,
    COUNT(DISTINCT o."OrderID") AS distinct_orders,
    COUNT(*) - COUNT(DISTINCT o."OrderID") AS extra_join_rows
FROM analytics.orders o
JOIN analytics.restaurants r
    ON r."RestaurantID" = o."RestaurantID"
WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
  AND o."DeliveryTimeMinutes" > 0;


\echo '7. DATE VIEW AND RESTAURANT JOIN CARDINALITY'

SELECT
    COUNT(*) AS joined_rows,
    COUNT(DISTINCT o."OrderID") AS distinct_orders,
    COUNT(*) - COUNT(DISTINCT o."OrderID") AS extra_join_rows
FROM analytics.orders o
JOIN analytics.v_orders_date_audit a
    ON a."OrderID" = o."OrderID"
JOIN analytics.restaurants r
    ON r."RestaurantID" = o."RestaurantID"
WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
  AND o."DeliveryTimeMinutes" > 0
  AND a.standardized_order_date IS NOT NULL;


\echo 'JOIN INTEGRITY AUDIT COMPLETED'
