
-- ============================================================
-- PHASE 13B: HISTORICAL FEATURE AVAILABILITY AUDIT
-- Prediction point: Customer places order (Option A)
-- Read-only audit. No source tables modified.
-- ============================================================

\echo '============================================================'
\echo '1. CUSTOMER AND RESTAURANT PRIMARY KEY UNIQUENESS'
\echo '============================================================'

SELECT
    'customers' AS source_table,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT "CustomerID") AS distinct_ids,
    COUNT(*) - COUNT(DISTINCT "CustomerID") AS duplicate_key_rows
FROM analytics.customers

UNION ALL

SELECT
    'restaurants',
    COUNT(*),
    COUNT(DISTINCT "RestaurantID"),
    COUNT(*) - COUNT(DISTINCT "RestaurantID")
FROM analytics.restaurants;


\echo '============================================================'
\echo '2. CUSTOMER PROFILE COVERAGE IN CANDIDATE COHORT'
\echo '============================================================'

WITH candidate AS (
    SELECT
        "OrderID",
        "CustomerID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(cu."CustomerID") AS matched_customer_rows,
    COUNT(cu."Age") AS age_available,
    COUNT(cu."Gender") AS gender_available,
    COUNT(cu."City") AS city_available,
    COUNT(cu."Membership") AS membership_available,
    COUNT(cu."PreferredCuisine") AS preferred_cuisine_available,
    COUNT(cu."RegistrationDate") AS registration_date_available
FROM candidate c
LEFT JOIN analytics.customers cu
    ON cu."CustomerID" = c."CustomerID";


\echo '============================================================'
\echo '3. RESTAURANT PROFILE COVERAGE IN CANDIDATE COHORT'
\echo '============================================================'

WITH candidate AS (
    SELECT
        "OrderID",
        "RestaurantID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(r."RestaurantID") AS matched_restaurant_rows,
    COUNT(r."Cuisine") AS cuisine_available,
    COUNT(r."Area") AS area_available,
    COUNT(r."RestaurantType") AS restaurant_type_available,
    COUNT(r."OpeningTime") AS opening_time_available,
    COUNT(r."ClosingTime") AS closing_time_available,
    COUNT(r."AverageCost") AS average_cost_available,
    COUNT(r."Rating") AS rating_available
FROM candidate c
LEFT JOIN analytics.restaurants r
    ON r."RestaurantID" = c."RestaurantID";


\echo '============================================================'
\echo '4. CUSTOMER REPEAT ORDER DISTRIBUTION'
\echo '============================================================'

WITH candidate AS (
    SELECT
        "CustomerID",
        COUNT(*) AS candidate_orders
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
    GROUP BY "CustomerID"
)
SELECT
    COUNT(*) AS customers_in_cohort,
    COUNT(*) FILTER (WHERE candidate_orders = 1)
        AS customers_with_one_candidate_order,
    COUNT(*) FILTER (WHERE candidate_orders BETWEEN 2 AND 5)
        AS customers_with_2_to_5_orders,
    COUNT(*) FILTER (WHERE candidate_orders > 5)
        AS customers_with_more_than_5_orders,
    MAX(candidate_orders) AS maximum_candidate_orders_per_customer
FROM candidate;


\echo '============================================================'
\echo '5. RESTAURANT REPEAT ORDER DISTRIBUTION'
\echo '============================================================'

WITH candidate AS (
    SELECT
        "RestaurantID",
        COUNT(*) AS candidate_orders
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
    GROUP BY "RestaurantID"
)
SELECT
    COUNT(*) AS restaurants_in_cohort,
    COUNT(*) FILTER (WHERE candidate_orders = 1)
        AS restaurants_with_one_candidate_order,
    COUNT(*) FILTER (WHERE candidate_orders BETWEEN 2 AND 10)
        AS restaurants_with_2_to_10_orders,
    COUNT(*) FILTER (WHERE candidate_orders > 10)
        AS restaurants_with_more_than_10_orders,
    MAX(candidate_orders) AS maximum_candidate_orders_per_restaurant
FROM candidate;


\echo '============================================================'
\echo '6. CUSTOMER PROFILE CATEGORY DISTRIBUTIONS'
\echo '============================================================'

SELECT
    COALESCE("Membership", '[MISSING]') AS membership,
    COUNT(*) AS customer_records
FROM analytics.customers
GROUP BY 1
ORDER BY customer_records DESC;

SELECT
    COALESCE("Gender", '[MISSING]') AS gender,
    COUNT(*) AS customer_records
FROM analytics.customers
GROUP BY 1
ORDER BY customer_records DESC;

SELECT
    COALESCE("PreferredCuisine", '[MISSING]') AS preferred_cuisine,
    COUNT(*) AS customer_records
FROM analytics.customers
GROUP BY 1
ORDER BY customer_records DESC
LIMIT 20;


\echo '============================================================'
\echo '7. RESTAURANT PROFILE CATEGORY DISTRIBUTIONS'
\echo '============================================================'

SELECT
    COALESCE("Cuisine", '[MISSING]') AS cuisine,
    COUNT(*) AS restaurant_records
FROM analytics.restaurants
GROUP BY 1
ORDER BY restaurant_records DESC
LIMIT 25;

SELECT
    COALESCE("RestaurantType", '[MISSING]') AS restaurant_type,
    COUNT(*) AS restaurant_records
FROM analytics.restaurants
GROUP BY 1
ORDER BY restaurant_records DESC;


\echo '============================================================'
\echo '8. CUSTOMER CITY VS RESTAURANT CITY COMPARISON'
\echo '============================================================'

WITH candidate AS (
    SELECT
        o."OrderID",
        cu."City" AS customer_city,
        r."City" AS restaurant_city
    FROM analytics.orders o
    LEFT JOIN analytics.customers cu
        ON cu."CustomerID" = o."CustomerID"
    LEFT JOIN analytics.restaurants r
        ON r."RestaurantID" = o."RestaurantID"
    WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
      AND o."DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(*) FILTER (
        WHERE customer_city IS NOT NULL
          AND restaurant_city IS NOT NULL
    ) AS both_cities_available,
    COUNT(*) FILTER (
        WHERE customer_city = restaurant_city
    ) AS same_city_orders,
    COUNT(*) FILTER (
        WHERE customer_city IS NOT NULL
          AND restaurant_city IS NOT NULL
          AND customer_city <> restaurant_city
    ) AS different_city_orders,
    COUNT(*) FILTER (
        WHERE customer_city IS NULL OR restaurant_city IS NULL
    ) AS at_least_one_city_missing
FROM candidate;


\echo '============================================================'
\echo '9. CANDIDATE COHORT BY FINAL ORDER STATUS'
\echo '============================================================'

SELECT
    "OrderStatus",
    COUNT(*) AS candidate_orders,
    MIN("DeliveryTimeMinutes") AS minimum_minutes,
    ROUND(AVG("DeliveryTimeMinutes"), 2) AS average_minutes,
    PERCENTILE_CONT(0.50) WITHIN GROUP (
        ORDER BY "DeliveryTimeMinutes"
    ) AS median_minutes,
    PERCENTILE_CONT(0.95) WITHIN GROUP (
        ORDER BY "DeliveryTimeMinutes"
    ) AS p95_minutes,
    MAX("DeliveryTimeMinutes") AS maximum_minutes
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 0
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";


\echo '============================================================'
\echo '10. ORDER TIME AVAILABILITY AND FORMAT'
\echo '============================================================'

SELECT
    COUNT(*) AS candidate_orders,
    COUNT("OrderTime") AS non_null_order_time,
    COUNT(*) FILTER (
        WHERE "OrderTime" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
    ) AS valid_24_hour_time,
    COUNT(*) FILTER (
        WHERE "OrderTime" IS NULL
           OR "OrderTime" !~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
    ) AS invalid_or_missing_time
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 0;


\echo '============================================================'
\echo '11. CUSTOMER AND RESTAURANT SNAPSHOT LIMITATION'
\echo '============================================================'

SELECT
    'customers' AS source_table,
    COUNT(*) AS records,
    COUNT("RegistrationDate") AS date_fields_available,
    'No historical profile snapshots audited' AS limitation
FROM analytics.customers

UNION ALL

SELECT
    'restaurants',
    COUNT(*),
    NULL::bigint,
    'No historical profile snapshots audited'
FROM analytics.restaurants;


\echo '============================================================'
\echo 'HISTORICAL FEATURE AVAILABILITY AUDIT COMPLETED'
\echo '============================================================'
