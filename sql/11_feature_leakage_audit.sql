
-- ============================================================
-- PHASE 11: FEATURE LEAKAGE AUDIT
-- Prediction point: Customer places the order (Option A)
-- Source data remains unchanged.
-- ============================================================

\echo '============================================================'
\echo '1. CANDIDATE COHORT AND CORE FIELD AVAILABILITY'
\echo '============================================================'

WITH candidate AS (
    SELECT *
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT("CustomerID") AS customer_id_available,
    COUNT("RestaurantID") AS restaurant_id_available,
    COUNT("DeliveryPartnerID") AS delivery_partner_id_available,
    COUNT("OrderDate") AS order_date_available,
    COUNT("OrderTime") AS order_time_available,
    COUNT("PaymentMethod") AS payment_method_available,
    COUNT("FoodCost") AS food_cost_available,
    COUNT("DeliveryFee") AS delivery_fee_available,
    COUNT("Discount") AS discount_available,
    COUNT("CouponCode") AS coupon_code_available,
    COUNT("GST") AS gst_available,
    COUNT("FinalAmount") AS final_amount_available
FROM candidate;


\echo '============================================================'
\echo '2. ORDER ITEM FEATURE AVAILABILITY'
\echo '============================================================'

WITH candidate AS (
    SELECT "OrderID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
),
item_summary AS (
    SELECT
        c."OrderID",
        COUNT(oi."OrderItemID") AS item_rows,
        SUM(oi."Quantity") AS total_quantity,
        COUNT(DISTINCT oi."FoodItemID") AS distinct_food_items,
        SUM(oi."TotalPrice") AS recorded_item_total,
        SUM(oi."UnitPrice" * oi."Quantity") AS calculated_item_total
    FROM candidate c
    LEFT JOIN analytics.order_items oi
        ON c."OrderID" = oi."OrderID"
    GROUP BY c."OrderID"
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(*) FILTER (WHERE item_rows > 0) AS orders_with_items,
    COUNT(*) FILTER (WHERE item_rows = 0) AS orders_without_items,
    ROUND(AVG(item_rows), 2) AS average_item_rows,
    ROUND(AVG(total_quantity), 2) AS average_quantity,
    ROUND(AVG(distinct_food_items), 2) AS average_distinct_food_items,
    COUNT(*) FILTER (WHERE recorded_item_total IS NULL)
        AS missing_recorded_item_total
FROM item_summary;


\echo '============================================================'
\echo '3. POST-ORDER FEEDBACK LEAKAGE CHECK'
\echo '============================================================'

WITH candidate AS (
    SELECT "OrderID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(DISTINCT c."OrderID") AS candidate_orders,
    COUNT(DISTINCT f."OrderID") AS orders_with_feedback,
    COUNT(DISTINCT f."FeedbackID") AS feedback_records,
    COUNT(f."CustomerRating") AS customer_rating_available,
    COUNT(f."DeliveryRating") AS delivery_rating_available,
    COUNT(f."FoodRating") AS food_rating_available,
    COUNT(f."Review") AS review_available,
    COUNT(f."Sentiment") AS sentiment_available
FROM candidate c
LEFT JOIN analytics.customer_feedback f
    ON c."OrderID" = f."OrderID";


\echo '============================================================'
\echo '4. PAYMENT INFORMATION AVAILABILITY'
\echo '============================================================'

WITH candidate AS (
    SELECT "OrderID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(DISTINCT c."OrderID") AS candidate_orders,
    COUNT(DISTINCT p."OrderID") AS orders_with_payment_records,
    COUNT(DISTINCT p."PaymentID") AS payment_records,
    COUNT(p."PaymentMethod") AS payment_method_available,
    COUNT(p."PaymentStatus") AS payment_status_available,
    COUNT(p."TransactionID") AS transaction_id_available,
    COUNT(p."PaymentDate") AS payment_date_available
FROM candidate c
LEFT JOIN analytics.payments p
    ON c."OrderID" = p."OrderID";


\echo '============================================================'
\echo '5. DELIVERY PARTNER FEATURE AVAILABILITY'
\echo '============================================================'

WITH candidate AS (
    SELECT DISTINCT
        "OrderID",
        "DeliveryPartnerID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(c."DeliveryPartnerID") AS assigned_partner_ids,
    COUNT(dp."DeliveryPartnerID") AS matched_partner_records,
    COUNT(dp."Age") AS partner_age_available,
    COUNT(dp."Gender") AS partner_gender_available,
    COUNT(dp."VehicleType") AS vehicle_type_available,
    COUNT(dp."City") AS partner_city_available,
    COUNT(dp."Rating") AS partner_rating_available,
    COUNT(dp."CompletedDeliveries") AS completed_deliveries_available,
    COUNT(dp."AverageDeliveryTime") AS historical_average_time_available
FROM candidate c
LEFT JOIN analytics.delivery_partners dp
    ON c."DeliveryPartnerID" = dp."DeliveryPartnerID";


\echo '============================================================'
\echo '6. RESTAURANT FEATURE AVAILABILITY'
\echo '============================================================'

WITH candidate AS (
    SELECT DISTINCT
        "OrderID",
        "RestaurantID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(r."RestaurantID") AS matched_restaurants,
    COUNT(r."Cuisine") AS cuisine_available,
    COUNT(r."Area") AS area_available,
    COUNT(r."Rating") AS restaurant_rating_available,
    COUNT(r."AverageCost") AS average_cost_available,
    COUNT(r."RestaurantType") AS restaurant_type_available,
    COUNT(r."Latitude") AS latitude_available,
    COUNT(r."Longitude") AS longitude_available,
    COUNT(r."OpeningTime") AS opening_time_available,
    COUNT(r."ClosingTime") AS closing_time_available
FROM candidate c
LEFT JOIN analytics.restaurants r
    ON c."RestaurantID" = r."RestaurantID";


\echo '============================================================'
\echo '7. CUSTOMER PROFILE FEATURE AVAILABILITY'
\echo '============================================================'

WITH candidate AS (
    SELECT DISTINCT
        "OrderID",
        "CustomerID"
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0
)
SELECT
    COUNT(*) AS candidate_orders,
    COUNT(cu."CustomerID") AS matched_customers,
    COUNT(cu."Age") AS age_available,
    COUNT(cu."Gender") AS gender_available,
    COUNT(cu."City") AS city_available,
    COUNT(cu."Membership") AS membership_available,
    COUNT(cu."PreferredCuisine") AS preferred_cuisine_available,
    COUNT(cu."TotalOrders") AS total_orders_available,
    COUNT(cu."RegistrationDate") AS registration_date_available
FROM candidate c
LEFT JOIN analytics.customers cu
    ON c."CustomerID" = cu."CustomerID";


\echo '============================================================'
\echo '8. TRAFFIC AND WEATHER DATA AVAILABILITY'
\echo '============================================================'

SELECT
    'traffic' AS source_table,
    COUNT(*) AS total_records,
    COUNT("City") AS city_available,
    COUNT("Date") AS date_available,
    COUNT("Time") AS time_available,
    COUNT("TrafficLevel") AS traffic_level_available,
    COUNT("AverageSpeed") AS average_speed_available
FROM analytics.traffic

UNION ALL

SELECT
    'weather',
    COUNT(*),
    COUNT("City"),
    COUNT("Date"),
    NULL::bigint,
    COUNT("WeatherCondition"),
    COUNT("Temperature")
FROM analytics.weather;


\echo '============================================================'
\echo '9. ORDER-LEVEL FIELDS THAT MUST NOT BE USED AS FEATURES'
\echo '============================================================'

SELECT
    "OrderStatus",
    COUNT(*) AS records,
    COUNT("DeliveryTimeMinutes") AS target_available,
    COUNT("FinalAmount") AS final_amount_available
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 0
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";

\echo '============================================================'
\echo 'FEATURE LEAKAGE AUDIT COMPLETED'
\echo '============================================================'
