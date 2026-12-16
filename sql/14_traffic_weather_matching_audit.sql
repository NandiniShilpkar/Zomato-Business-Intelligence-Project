
-- PHASE 12C: TRAFFIC AND WEATHER MATCHING AUDIT
-- Read-only. No source tables modified.

\echo '1. VALID ORDER TIMESTAMP COHORT'

WITH orders AS (
    SELECT
        o."OrderID",
        r."City",
        a.standardized_order_date
            + o."OrderTime"::time AS order_timestamp
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit a
        ON a."OrderID" = o."OrderID"
    JOIN analytics.restaurants r
        ON r."RestaurantID" = o."RestaurantID"
    WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
      AND o."DeliveryTimeMinutes" > 0
      AND a.standardized_order_date IS NOT NULL
      AND o."OrderTime" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
)
SELECT
    COUNT(*) AS valid_timestamp_orders,
    COUNT(DISTINCT "City") AS cities,
    MIN(order_timestamp) AS earliest_order,
    MAX(order_timestamp) AS latest_order
FROM orders;


\echo '2. SAFE TRAFFIC DATE PARSING AND PRIOR MATCHING'

WITH traffic_parsed AS (
    SELECT
        "TrafficID",
        "City",
        "Time"::time AS traffic_time,
        CASE
            WHEN "Date" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
                THEN "Date"::date
            WHEN "Date" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
                THEN TO_DATE("Date", 'YYYY.MM.DD')
            WHEN "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                 AND SPLIT_PART("Date", '/', 1)::int > 12
                THEN TO_DATE("Date", 'DD/MM/YYYY')
            WHEN "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                 AND SPLIT_PART("Date", '/', 2)::int > 12
                THEN TO_DATE("Date", 'MM/DD/YYYY')
            WHEN "Date" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
                 AND SPLIT_PART("Date", '-', 1)::int > 12
                THEN TO_DATE("Date", 'DD-MM-YYYY')
            ELSE NULL
        END AS traffic_date,
        "TrafficLevel",
        "AverageSpeed"
    FROM analytics.traffic
    WHERE "Time" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
),
traffic_timestamps AS (
    SELECT *,
        traffic_date + traffic_time AS observation_timestamp
    FROM traffic_parsed
    WHERE traffic_date IS NOT NULL
),
orders AS (
    SELECT
        o."OrderID",
        r."City",
        a.standardized_order_date
            + o."OrderTime"::time AS order_timestamp
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit a
        ON a."OrderID" = o."OrderID"
    JOIN analytics.restaurants r
        ON r."RestaurantID" = o."RestaurantID"
    WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
      AND o."DeliveryTimeMinutes" > 0
      AND a.standardized_order_date IS NOT NULL
      AND o."OrderTime" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
),
matches AS (
    SELECT
        o."OrderID",
        o.order_timestamp,
        t.observation_timestamp,
        t."TrafficLevel",
        t."AverageSpeed",
        EXTRACT(EPOCH FROM (
            o.order_timestamp - t.observation_timestamp
        )) / 60 AS minutes_before_order
    FROM orders o
    LEFT JOIN LATERAL (
        SELECT *
        FROM traffic_timestamps t
        WHERE t."City" = o."City"
          AND t.observation_timestamp <= o.order_timestamp
        ORDER BY t.observation_timestamp DESC
        LIMIT 1
    ) t ON TRUE
)
SELECT
    COUNT(*) AS orders,
    COUNT(observation_timestamp) AS matched_orders,
    COUNT(*) FILTER (
        WHERE minutes_before_order <= 60
    ) AS match_within_60_minutes,
    COUNT(*) FILTER (
        WHERE minutes_before_order > 60
          AND minutes_before_order <= 180
    ) AS match_1_to_3_hours_old,
    COUNT(*) FILTER (
        WHERE minutes_before_order > 180
    ) AS match_over_3_hours_old,
    COUNT(*) FILTER (
        WHERE observation_timestamp IS NULL
    ) AS unmatched_orders,
    ROUND(AVG(minutes_before_order)::numeric, 2)
        AS average_observation_age_minutes
FROM matches;


\echo '3. WEATHER SAME-DAY CITY MATCHING COVERAGE'

WITH weather_parsed AS (
    SELECT
        "WeatherID",
        "City",
        CASE
            WHEN "Date" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
                THEN "Date"::date
            WHEN "Date" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
                THEN TO_DATE("Date", 'YYYY.MM.DD')
            WHEN "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                 AND SPLIT_PART("Date", '/', 1)::int > 12
                THEN TO_DATE("Date", 'DD/MM/YYYY')
            WHEN "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                 AND SPLIT_PART("Date", '/', 2)::int > 12
                THEN TO_DATE("Date", 'MM/DD/YYYY')
            WHEN "Date" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
                 AND SPLIT_PART("Date", '-', 1)::int > 12
                THEN TO_DATE("Date", 'DD-MM-YYYY')
            ELSE NULL
        END AS weather_date,
        "Temperature",
        "Rainfall",
        "Humidity",
        "WeatherCondition"
    FROM analytics.weather
),
orders AS (
    SELECT
        o."OrderID",
        r."City",
        a.standardized_order_date
            AS order_date
    FROM analytics.orders o
    JOIN analytics.v_orders_date_audit a
        ON a."OrderID" = o."OrderID"
    JOIN analytics.restaurants r
        ON r."RestaurantID" = o."RestaurantID"
    WHERE o."OrderStatus" IN ('Delivered', 'Delivered Late')
      AND o."DeliveryTimeMinutes" > 0
      AND a.standardized_order_date IS NOT NULL
)
SELECT
    COUNT(*) AS valid_date_orders,
    COUNT(w."WeatherID") AS same_city_same_day_matches,
    COUNT(*) FILTER (
        WHERE w."Temperature" IS NOT NULL
    ) AS temperature_available,
    COUNT(*) FILTER (
        WHERE w."Rainfall" IS NOT NULL
    ) AS rainfall_available,
    COUNT(*) FILTER (
        WHERE w."Humidity" IS NOT NULL
    ) AS humidity_available,
    COUNT(*) FILTER (
        WHERE w."WeatherCondition" IS NOT NULL
    ) AS weather_condition_available
FROM orders o
LEFT JOIN weather_parsed w
    ON w."City" = o."City"
   AND w.weather_date = o.order_date;


\echo '4. WEATHER SAME-DAY MATCHES ARE NOT PROOF OF FORECAST AVAILABILITY'
SELECT
    COUNT(*) AS weather_records,
    COUNT(*) FILTER (
        WHERE "City" IS NULL
    ) AS missing_city,
    COUNT(*) FILTER (
        WHERE "Rainfall" IS NULL
    ) AS missing_rainfall
FROM analytics.weather;

\echo 'TRAFFIC AND WEATHER MATCHING AUDIT COMPLETED'
