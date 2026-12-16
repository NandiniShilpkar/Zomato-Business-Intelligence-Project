
-- PHASE 12E: CORRECTED WEATHER MATCHING AUDIT
-- Same validated timestamp cohort as traffic audit.
-- Read-only; no source data modified.

\echo '1. WEATHER MATCHING USING EXACT TRAFFIC COHORT'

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
weather_daily AS (
    SELECT
        "City",
        weather_date,
        COUNT(*) AS weather_rows,
        COUNT("Temperature") AS temperature_rows,
        COUNT("Rainfall") AS rainfall_rows,
        COUNT("Humidity") AS humidity_rows,
        COUNT("WeatherCondition") AS condition_rows
    FROM weather_parsed
    WHERE weather_date IS NOT NULL
      AND "City" IS NOT NULL
    GROUP BY "City", weather_date
),
orders AS (
    SELECT
        o."OrderID",
        r."City",
        a.standardized_order_date + o."OrderTime"::time
            AS order_timestamp,
        a.standardized_order_date AS order_date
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
    COUNT(*) FILTER (
        WHERE w.weather_date IS NOT NULL
    ) AS matched_orders,
    COUNT(*) FILTER (
        WHERE w.weather_rows > 1
    ) AS orders_with_multiple_weather_rows,
    COUNT(*) FILTER (
        WHERE w.weather_rows = 1
    ) AS orders_with_single_weather_row,
    COUNT(*) FILTER (
        WHERE w.weather_date IS NULL
    ) AS unmatched_orders,
    COUNT(*) FILTER (
        WHERE w.temperature_rows > 0
    ) AS temperature_available,
    COUNT(*) FILTER (
        WHERE w.rainfall_rows > 0
    ) AS rainfall_available,
    COUNT(*) FILTER (
        WHERE w.humidity_rows > 0
    ) AS humidity_available,
    COUNT(*) FILTER (
        WHERE w.condition_rows > 0
    ) AS weather_condition_available
FROM orders o
LEFT JOIN weather_daily w
    ON w."City" = o."City"
   AND w.weather_date = o.order_date;


\echo '2. WEATHER SOURCE DATE DUPLICATION'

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
        END AS weather_date
    FROM analytics.weather
),
daily AS (
    SELECT
        "City",
        weather_date,
        COUNT(*) AS records
    FROM weather_parsed
    WHERE weather_date IS NOT NULL
      AND "City" IS NOT NULL
    GROUP BY "City", weather_date
)
SELECT
    COUNT(*) AS distinct_city_date_pairs,
    SUM(records) AS source_records,
    COUNT(*) FILTER (WHERE records > 1)
        AS city_dates_with_multiple_records,
    MAX(records) AS maximum_records_per_city_date
FROM daily;


\echo '3. EXAMPLES OF MULTIPLE WEATHER RECORDS PER CITY DATE'

WITH weather_parsed AS (
    SELECT
        "WeatherID",
        "City",
        "Date",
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
        END AS weather_date
    FROM analytics.weather
)
SELECT
    "City",
    weather_date,
    COUNT(*) AS records
FROM weather_parsed
WHERE weather_date IS NOT NULL
  AND "City" IS NOT NULL
GROUP BY "City", weather_date
HAVING COUNT(*) > 1
ORDER BY records DESC
LIMIT 20;


\echo 'CORRECTED WEATHER MATCHING AUDIT COMPLETED'
