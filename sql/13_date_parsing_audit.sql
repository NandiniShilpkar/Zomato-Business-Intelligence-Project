
\echo '1. CUSTOMER REGISTRATION DATE FORMAT DETAILS'

SELECT
    CASE
        WHEN "RegistrationDate" ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
            THEN 'ISO_DATE'
        WHEN "RegistrationDate" ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
            THEN 'DOT_YEAR_FIRST'
        WHEN "RegistrationDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
            THEN 'SLASH_DATE'
        WHEN "RegistrationDate" ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
            THEN 'DASH_DATE'
        WHEN "RegistrationDate" ~ '^[0-9]{1,2}\s+[A-Za-z]{3,9}\s+[0-9]{4}$'
            THEN 'TEXT_MONTH'
        ELSE 'OTHER'
    END AS format_type,
    COUNT(*) AS records,
    MIN("RegistrationDate") AS sample_min,
    MAX("RegistrationDate") AS sample_max
FROM analytics.customers
GROUP BY 1
ORDER BY records DESC;


\echo '2. CUSTOMER SLASH DATE AMBIGUITY'

WITH parts AS (
    SELECT
        "RegistrationDate",
        SPLIT_PART("RegistrationDate", '/', 1)::int AS first_part,
        SPLIT_PART("RegistrationDate", '/', 2)::int AS second_part
    FROM analytics.customers
    WHERE "RegistrationDate" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
)
SELECT
    CASE
        WHEN first_part > 12 AND second_part <= 12
            THEN 'DEFINITE_DD_MM'
        WHEN second_part > 12 AND first_part <= 12
            THEN 'DEFINITE_MM_DD'
        WHEN first_part <= 12 AND second_part <= 12
            THEN 'AMBIGUOUS'
        ELSE 'INVALID_COMPONENTS'
    END AS classification,
    COUNT(*) AS records
FROM parts
GROUP BY 1
ORDER BY 1;


\echo '3. TRAFFIC SLASH DATE AMBIGUITY'

WITH parts AS (
    SELECT
        SPLIT_PART("Date", '/', 1)::int AS first_part,
        SPLIT_PART("Date", '/', 2)::int AS second_part
    FROM analytics.traffic
    WHERE "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
)
SELECT
    CASE
        WHEN first_part > 12 AND second_part <= 12
            THEN 'DEFINITE_DD_MM'
        WHEN second_part > 12 AND first_part <= 12
            THEN 'DEFINITE_MM_DD'
        WHEN first_part <= 12 AND second_part <= 12
            THEN 'AMBIGUOUS'
        ELSE 'INVALID_COMPONENTS'
    END AS classification,
    COUNT(*) AS records
FROM parts
GROUP BY 1
ORDER BY 1;


\echo '4. WEATHER SLASH DATE AMBIGUITY'

WITH parts AS (
    SELECT
        SPLIT_PART("Date", '/', 1)::int AS first_part,
        SPLIT_PART("Date", '/', 2)::int AS second_part
    FROM analytics.weather
    WHERE "Date" ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
)
SELECT
    CASE
        WHEN first_part > 12 AND second_part <= 12
            THEN 'DEFINITE_DD_MM'
        WHEN second_part > 12 AND first_part <= 12
            THEN 'DEFINITE_MM_DD'
        WHEN first_part <= 12 AND second_part <= 12
            THEN 'AMBIGUOUS'
        ELSE 'INVALID_COMPONENTS'
    END AS classification,
    COUNT(*) AS records
FROM parts
GROUP BY 1
ORDER BY 1;


\echo '5. CUSTOMER REGISTRATION DATE SAMPLES'

SELECT
    "CustomerID",
    "RegistrationDate"
FROM analytics.customers
WHERE "RegistrationDate" IS NOT NULL
  AND "RegistrationDate" !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
ORDER BY "CustomerID"
LIMIT 40;


\echo '6. TRAFFIC AND WEATHER CITY COVERAGE'

SELECT
    'traffic' AS source,
    COUNT(*) AS total_records,
    COUNT(DISTINCT "City") AS distinct_cities,
    COUNT(*) FILTER (
        WHERE "City" IS NULL OR BTRIM("City") = ''
    ) AS missing_city
FROM analytics.traffic

UNION ALL

SELECT
    'weather',
    COUNT(*),
    COUNT(DISTINCT "City"),
    COUNT(*) FILTER (
        WHERE "City" IS NULL OR BTRIM("City") = ''
    )
FROM analytics.weather;


\echo 'DATE PARSING AUDIT COMPLETED'
