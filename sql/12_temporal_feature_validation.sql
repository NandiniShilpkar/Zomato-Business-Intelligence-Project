
-- ============================================================
-- PHASE 12: TEMPORAL FEATURE VALIDATION
-- Prediction point: Customer places the order (Option A)
-- Read-only audit. No source data is modified.
-- ============================================================

\echo '============================================================'
\echo '1. ORDER DATE AUDIT VIEW STRUCTURE'
\echo '============================================================'

SELECT
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'analytics'
  AND table_name = 'v_orders_date_audit'
ORDER BY ordinal_position;


\echo '============================================================'
\echo '2. ORDER DATE AND ORDER TIME FORMAT DISTRIBUTION'
\echo '============================================================'

SELECT
    CASE
        WHEN "OrderDate" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
            THEN 'YYYY.MM.DD'
        WHEN "OrderDate" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
            THEN 'YYYY-MM-DD'
        WHEN "OrderDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
            THEN 'SLASH_DATE'
        WHEN "OrderDate" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
            THEN 'DASH_DATE'
        ELSE 'OTHER_OR_MISSING'
    END AS date_format,
    COUNT(*) AS records
FROM analytics.orders
GROUP BY 1
ORDER BY records DESC;

SELECT
    CASE
        WHEN "OrderTime" IS NULL OR BTRIM("OrderTime") = ''
            THEN 'MISSING'
        WHEN "OrderTime" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
            THEN '24_HOUR_TIME'
        WHEN "OrderTime" ~* '^[0-9]{1,2}:[0-9]{2}(:[0-9]{2})?\s*(AM|PM)$'
            THEN '12_HOUR_TIME'
        ELSE 'OTHER_FORMAT'
    END AS time_format,
    COUNT(*) AS records
FROM analytics.orders
GROUP BY 1
ORDER BY records DESC;


\echo '============================================================'
\echo '3. CUSTOMER REGISTRATION DATE FORMAT AUDIT'
\echo '============================================================'

SELECT
    CASE
        WHEN "RegistrationDate" IS NULL
          OR BTRIM("RegistrationDate") = ''
            THEN 'MISSING'
        WHEN "RegistrationDate" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
            THEN 'YYYY-MM-DD'
        WHEN "RegistrationDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
            THEN 'SLASH_DATE'
        WHEN "RegistrationDate" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
            THEN 'DASH_DATE'
        WHEN "RegistrationDate" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
            THEN 'YYYY.MM.DD'
        ELSE 'OTHER_FORMAT'
    END AS registration_date_format,
    COUNT(*) AS records
FROM analytics.customers
GROUP BY 1
ORDER BY records DESC;

SELECT
    "RegistrationDate",
    COUNT(*) AS records
FROM analytics.customers
GROUP BY "RegistrationDate"
ORDER BY records DESC
LIMIT 15;


\echo '============================================================'
\echo '4. CUSTOMER REGISTRATION DATE SAMPLE'
\echo '============================================================'

SELECT
    "CustomerID",
    "RegistrationDate",
    "City",
    "Membership",
    "TotalOrders"
FROM analytics.customers
WHERE "RegistrationDate" IS NOT NULL
ORDER BY "CustomerID"
LIMIT 20;


\echo '============================================================'
\echo '5. TRAFFIC DATE AND TIME FORMAT AUDIT'
\echo '============================================================'

SELECT
    CASE
        WHEN "Date" IS NULL OR BTRIM("Date") = ''
            THEN 'MISSING'
        WHEN "Date" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
            THEN 'YYYY-MM-DD'
        WHEN "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
            THEN 'SLASH_DATE'
        WHEN "Date" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
            THEN 'DASH_DATE'
        WHEN "Date" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
            THEN 'YYYY.MM.DD'
        ELSE 'OTHER_FORMAT'
    END AS traffic_date_format,
    COUNT(*) AS records
FROM analytics.traffic
GROUP BY 1
ORDER BY records DESC;

SELECT
    CASE
        WHEN "Time" IS NULL OR BTRIM("Time") = ''
            THEN 'MISSING'
        WHEN "Time" ~ '^[0-9]{2}:[0-9]{2}(:[0-9]{2})?$'
            THEN '24_HOUR_TIME'
        WHEN "Time" ~* '^[0-9]{1,2}:[0-9]{2}(:[0-9]{2})?\s*(AM|PM)$'
            THEN '12_HOUR_TIME'
        ELSE 'OTHER_FORMAT'
    END AS traffic_time_format,
    COUNT(*) AS records
FROM analytics.traffic
GROUP BY 1
ORDER BY records DESC;


\echo '============================================================'
\echo '6. TRAFFIC OBSERVATION SAMPLE'
\echo '============================================================'

SELECT
    "TrafficID",
    "City",
    "Date",
    "Time",
    "TrafficLevel",
    "AverageSpeed"
FROM analytics.traffic
ORDER BY "TrafficID"
LIMIT 20;


\echo '============================================================'
\echo '7. WEATHER DATE AND CITY AVAILABILITY AUDIT'
\echo '============================================================'

SELECT
    CASE
        WHEN "Date" IS NULL OR BTRIM("Date") = ''
            THEN 'MISSING'
        WHEN "Date" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
            THEN 'YYYY-MM-DD'
        WHEN "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
            THEN 'SLASH_DATE'
        WHEN "Date" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
            THEN 'DASH_DATE'
        WHEN "Date" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
            THEN 'YYYY.MM.DD'
        ELSE 'OTHER_FORMAT'
    END AS weather_date_format,
    COUNT(*) AS records,
    COUNT("City") AS city_available,
    COUNT("Temperature") AS temperature_available,
    COUNT("Rainfall") AS rainfall_available,
    COUNT("Humidity") AS humidity_available
FROM analytics.weather
GROUP BY 1
ORDER BY records DESC;


\echo '============================================================'
\echo '8. WEATHER OBSERVATION SAMPLE'
\echo '============================================================'

SELECT
    "WeatherID",
    "City",
    "Date",
    "Temperature",
    "Rainfall",
    "Humidity",
    "WeatherCondition"
FROM analytics.weather
ORDER BY "WeatherID"
LIMIT 20;


\echo '============================================================'
\echo '9. CUSTOMER REGISTRATION DATE MISSINGNESS'
\echo '============================================================'

SELECT
    COUNT(*) AS total_customers,
    COUNT("RegistrationDate") AS registration_date_available,
    COUNT(*) FILTER (
        WHERE "RegistrationDate" IS NULL
           OR BTRIM("RegistrationDate") = ''
    ) AS registration_date_missing
FROM analytics.customers;


\echo '============================================================'
\echo '10. RESTAURANT PROFILE AVAILABILITY'
\echo '============================================================'

SELECT
    COUNT(*) AS total_restaurants,
    COUNT("Cuisine") AS cuisine_available,
    COUNT("Rating") AS rating_available,
    COUNT("AverageCost") AS average_cost_available,
    COUNT("Area") AS area_available,
    COUNT("OpeningTime") AS opening_time_available,
    COUNT("ClosingTime") AS closing_time_available
FROM analytics.restaurants;


\echo '============================================================'
\echo 'TEMPORAL FEATURE VALIDATION AUDIT COMPLETED'
\echo '============================================================'
