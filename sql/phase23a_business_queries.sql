-- 01_order_status_distribution
SELECT "OrderStatus", COUNT(*) AS order_count,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY order_count DESC;


-- 02_overall_order_amount_summary
SELECT COUNT(*) AS total_orders,
       COUNT("FinalAmount") AS valid_amount_orders,
       ROUND(SUM("FinalAmount")::numeric, 2) AS total_recorded_amount,
       ROUND(AVG("FinalAmount")::numeric, 2) AS average_recorded_amount,
       MIN("FinalAmount") AS minimum_recorded_amount,
       MAX("FinalAmount") AS maximum_recorded_amount
FROM analytics.orders;


-- 03_recorded_amount_by_status
SELECT "OrderStatus", COUNT(*) AS order_count,
       COUNT("FinalAmount") AS valid_amount_count,
       ROUND(SUM("FinalAmount")::numeric, 2) AS recorded_amount,
       ROUND(AVG("FinalAmount")::numeric, 2) AS average_recorded_amount
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY recorded_amount DESC NULLS LAST;


-- 04_delivery_time_by_status
SELECT "OrderStatus", COUNT(*) AS orders_with_positive_delivery_time,
       ROUND(AVG("DeliveryTimeMinutes")::numeric, 2) AS average_minutes,
       PERCENTILE_CONT(0.5) WITHIN GROUP
         (ORDER BY "DeliveryTimeMinutes") AS median_minutes,
       PERCENTILE_CONT(0.95) WITHIN GROUP
         (ORDER BY "DeliveryTimeMinutes") AS p95_minutes
FROM analytics.orders
WHERE "DeliveryTimeMinutes" > 0
GROUP BY "OrderStatus"
ORDER BY average_minutes DESC;


-- 05_hourly_order_volume
SELECT SUBSTRING("OrderTime" FROM 1 FOR 2) AS order_hour,
       COUNT(*) AS order_count
FROM analytics.orders
WHERE "OrderTime" ~ '^[0-2][0-9]:[0-5][0-9]'
  AND CAST(SUBSTRING("OrderTime" FROM 1 FOR 2) AS INTEGER) BETWEEN 0 AND 23
GROUP BY order_hour
ORDER BY order_hour;


-- 06_city_order_volume
SELECT r."City", COUNT(*) AS order_count,
       COUNT(DISTINCT o."CustomerID") AS distinct_customers
FROM analytics.orders o
JOIN analytics.restaurants r
  ON o."RestaurantID" = r."RestaurantID"
GROUP BY r."City"
ORDER BY order_count DESC;


-- 07_city_delivery_performance
SELECT r."City", COUNT(*) AS delivered_orders,
       ROUND(AVG(o."DeliveryTimeMinutes")::numeric, 2) AS average_minutes,
       PERCENTILE_CONT(0.5) WITHIN GROUP
         (ORDER BY o."DeliveryTimeMinutes") AS median_minutes
FROM analytics.orders o
JOIN analytics.restaurants r
  ON o."RestaurantID" = r."RestaurantID"
WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
  AND o."DeliveryTimeMinutes" > 0
GROUP BY r."City"
ORDER BY average_minutes DESC;


-- 08_restaurant_order_ranking
SELECT r."RestaurantID", r."RestaurantName", r."City",
       COUNT(o."OrderID") AS order_count,
       ROUND(AVG(o."DeliveryTimeMinutes")::numeric, 2)
         AS average_delivery_minutes
FROM analytics.restaurants r
JOIN analytics.orders o
  ON r."RestaurantID" = o."RestaurantID"
GROUP BY r."RestaurantID", r."RestaurantName", r."City"
ORDER BY order_count DESC
LIMIT 20;


-- 09_cuisine_order_volume
SELECT r."Cuisine", COUNT(o."OrderID") AS order_count,
       COUNT(*) FILTER (WHERE o."OrderStatus" = 'Cancelled')
         AS cancelled_orders,
       ROUND(100.0 * COUNT(*) FILTER
         (WHERE o."OrderStatus" = 'Cancelled')
         / NULLIF(COUNT(*), 0), 2) AS cancellation_percentage
FROM analytics.orders o
JOIN analytics.restaurants r
  ON o."RestaurantID" = r."RestaurantID"
GROUP BY r."Cuisine"
ORDER BY order_count DESC;


-- 10_restaurant_cancellation_analysis
SELECT r."RestaurantID", r."RestaurantName", r."City",
       COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE o."OrderStatus" = 'Cancelled')
         AS cancelled_orders,
       ROUND(100.0 * COUNT(*) FILTER
         (WHERE o."OrderStatus" = 'Cancelled')
         / NULLIF(COUNT(*), 0), 2) AS cancellation_percentage
FROM analytics.orders o
JOIN analytics.restaurants r
  ON o."RestaurantID" = r."RestaurantID"
GROUP BY r."RestaurantID", r."RestaurantName", r."City"
HAVING COUNT(*) >= 10
ORDER BY cancellation_percentage DESC, total_orders DESC;


-- 11_customer_order_frequency
WITH customer_counts AS (
    SELECT "CustomerID", COUNT(*) AS order_count
    FROM analytics.orders
    WHERE "CustomerID" IS NOT NULL
    GROUP BY "CustomerID"
)
SELECT order_count, COUNT(*) AS customer_count
FROM customer_counts
GROUP BY order_count
ORDER BY order_count;


-- 12_customer_membership_order_volume
SELECT c."Membership", COUNT(o."OrderID") AS order_count,
       COUNT(DISTINCT c."CustomerID") AS matched_customers
FROM analytics.customers c
JOIN analytics.orders o
  ON c."CustomerID" = o."CustomerID"
GROUP BY c."Membership"
ORDER BY order_count DESC;


-- 13_customer_preferred_cuisine
SELECT c."PreferredCuisine", COUNT(o."OrderID") AS order_count,
       COUNT(DISTINCT c."CustomerID") AS customer_count
FROM analytics.customers c
JOIN analytics.orders o
  ON c."CustomerID" = o."CustomerID"
GROUP BY c."PreferredCuisine"
ORDER BY order_count DESC;


-- 14_payment_status_distribution
SELECT "PaymentStatus", COUNT(*) AS payment_records
FROM analytics.payments
GROUP BY "PaymentStatus"
ORDER BY payment_records DESC;


-- 15_payment_method_distribution
SELECT "PaymentMethod", COUNT(*) AS payment_records
FROM analytics.payments
GROUP BY "PaymentMethod"
ORDER BY payment_records DESC;


-- 16_coupon_usage
SELECT
    CASE WHEN "CouponCode" IS NULL OR TRIM("CouponCode") = ''
         OR "CouponCode" = 'NO_COUPON'
         THEN 'NO_COUPON' ELSE "CouponCode" END AS coupon_group,
    COUNT(*) AS order_count,
    ROUND(AVG("Discount")::numeric, 2) AS average_recorded_discount
FROM analytics.orders
GROUP BY coupon_group
ORDER BY order_count DESC;


-- 17_feedback_rating_summary
SELECT COUNT(*) AS feedback_records,
       ROUND(AVG("CustomerRating")::numeric, 2) AS average_customer_rating,
       ROUND(AVG("DeliveryRating")::numeric, 2) AS average_delivery_rating,
       ROUND(AVG("FoodRating")::numeric, 2) AS average_food_rating
FROM analytics.customer_feedback;


-- 18_feedback_sentiment_distribution
SELECT "Sentiment", COUNT(*) AS feedback_count
FROM analytics.customer_feedback
GROUP BY "Sentiment"
ORDER BY feedback_count DESC;


-- 19_menu_category_distribution
SELECT "Category", COUNT(*) AS menu_items,
       ROUND(AVG("Price")::numeric, 2) AS average_listed_price,
       ROUND(AVG("PreparationTime")::numeric, 2)
         AS average_listed_preparation_minutes
FROM analytics.menu
GROUP BY "Category"
ORDER BY menu_items DESC;


-- 20_delivery_partner_workload
SELECT "VehicleType", COUNT(*) AS partner_count,
       SUM("CompletedDeliveries") AS reported_completed_deliveries,
       ROUND(AVG("Rating")::numeric, 2) AS average_partner_rating,
       ROUND(AVG("AverageDeliveryTime")::numeric, 2)
         AS reported_average_delivery_time
FROM analytics.delivery_partners
GROUP BY "VehicleType"
ORDER BY reported_completed_deliveries DESC;


-- 21_traffic_level_distribution
SELECT "TrafficLevel", COUNT(*) AS observations,
       ROUND(AVG("AverageSpeed")::numeric, 2) AS average_speed
FROM analytics.traffic
GROUP BY "TrafficLevel"
ORDER BY observations DESC;


-- 22_weather_condition_distribution
SELECT "WeatherCondition", COUNT(*) AS observations,
       ROUND(AVG("Temperature")::numeric, 2) AS average_temperature,
       ROUND(AVG("Rainfall")::numeric, 2) AS average_rainfall
FROM analytics.weather
GROUP BY "WeatherCondition"
ORDER BY observations DESC;


-- 23_order_item_category_mix
SELECT m."Category",
       COUNT(*) AS order_item_rows,
       SUM(oi."Quantity") AS recorded_quantity_sum,
       ROUND(SUM(oi."TotalPrice")::numeric, 2) AS recorded_line_amount
FROM analytics.order_items oi
JOIN analytics.menu m
  ON oi."FoodItemID" = m."FoodItemID"
GROUP BY m."Category"
ORDER BY order_item_rows DESC;


-- 24_order_amount_distribution
SELECT
    COUNT("FinalAmount") AS valid_amount_count,
    PERCENTILE_CONT(0.25) WITHIN GROUP
      (ORDER BY "FinalAmount") AS p25,
    PERCENTILE_CONT(0.50) WITHIN GROUP
      (ORDER BY "FinalAmount") AS median_amount,
    PERCENTILE_CONT(0.75) WITHIN GROUP
      (ORDER BY "FinalAmount") AS p75,
    PERCENTILE_CONT(0.95) WITHIN GROUP
      (ORDER BY "FinalAmount") AS p95
FROM analytics.orders
WHERE "FinalAmount" IS NOT NULL;
