-- 1. Count records by date classification
SELECT
    date_classification,
    COUNT(*) AS total_records,
    COUNT(standardized_order_date) AS converted_dates,
    COUNT(*) FILTER (
        WHERE standardized_order_date IS NULL
    ) AS unconverted_dates
FROM analytics.v_orders_date_audit
GROUP BY date_classification
ORDER BY total_records DESC;


-- 2. Check sample converted dates
SELECT
    original_order_date,
    date_classification,
    standardized_order_date
FROM analytics.v_orders_date_audit
ORDER BY original_order_date
LIMIT 30;


-- 3. Check total view records
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT "OrderID") AS unique_orders
FROM analytics.v_orders_date_audit;
-- 4. Check calendar validity of converted dates
SELECT
    COUNT(*) AS converted_records,
    COUNT(*) FILTER (
        WHERE
            EXTRACT(YEAR FROM standardized_order_date)::int <>
                CASE
                    WHEN date_classification IN (
                        'ISO_YYYY_MM_DD',
                        'YYYY_MM_DD_DOT'
                    )
                    THEN SPLIT_PART(original_order_date,
                        CASE
                            WHEN date_classification = 'ISO_YYYY_MM_DD'
                            THEN '-'
                            ELSE '.'
                        END, 1)::int

                    ELSE SPLIT_PART(original_order_date,
                        CASE
                            WHEN date_classification LIKE '%DASH'
                            THEN '-'
                            ELSE '/'
                        END, 3)::int
                END
    ) AS year_mismatches
FROM analytics.v_orders_date_audit
WHERE standardized_order_date IS NOT NULL;
-- 5. Validate complete date components
SELECT
    COUNT(*) AS converted_records,

    COUNT(*) FILTER (
        WHERE
            EXTRACT(YEAR FROM standardized_order_date)::int <>
            CASE
                WHEN date_classification IN (
                    'ISO_YYYY_MM_DD',
                    'YYYY_MM_DD_DOT'
                )
                THEN SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification = 'ISO_YYYY_MM_DD'
                        THEN '-'
                        ELSE '.'
                    END, 1)::int
                ELSE SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification LIKE '%DASH'
                        THEN '-'
                        ELSE '/'
                    END, 3)::int
            END

        OR EXTRACT(MONTH FROM standardized_order_date)::int <>
            CASE
                WHEN date_classification IN (
                    'ISO_YYYY_MM_DD',
                    'YYYY_MM_DD_DOT'
                )
                THEN SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification = 'ISO_YYYY_MM_DD'
                        THEN '-'
                        ELSE '.'
                    END, 2)::int

                WHEN date_classification IN (
                    'DD_MM_YYYY_DASH',
                    'DD_MM_YYYY_SLASH'
                )
                THEN SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification LIKE '%DASH'
                        THEN '-'
                        ELSE '/'
                    END, 2)::int

                ELSE SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification LIKE '%DASH'
                        THEN '-'
                        ELSE '/'
                    END, 1)::int
            END

        OR EXTRACT(DAY FROM standardized_order_date)::int <>
            CASE
                WHEN date_classification IN (
                    'ISO_YYYY_MM_DD',
                    'YYYY_MM_DD_DOT'
                )
                THEN SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification = 'ISO_YYYY_MM_DD'
                        THEN '-'
                        ELSE '.'
                    END, 3)::int

                WHEN date_classification IN (
                    'DD_MM_YYYY_DASH',
                    'DD_MM_YYYY_SLASH'
                )
                THEN SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification LIKE '%DASH'
                        THEN '-'
                        ELSE '/'
                    END, 1)::int

                ELSE SPLIT_PART(original_order_date,
                    CASE
                        WHEN date_classification LIKE '%DASH'
                        THEN '-'
                        ELSE '/'
                    END, 2)::int
            END
    ) AS component_mismatches

FROM analytics.v_orders_date_audit
WHERE standardized_order_date IS NOT NULL;
-- Investigate ambiguous date distribution

SELECT
    date_classification,
    original_order_date,
    COUNT(*) AS record_count
FROM analytics.v_orders_date_audit
WHERE standardized_order_date IS NULL
GROUP BY
    date_classification,
    original_order_date
ORDER BY
    date_classification,
    original_order_date
LIMIT 50;

-- Check ambiguous date frequency by year-like component

SELECT
    date_classification,
    SUBSTRING(original_order_date FROM 1 FOR 4) AS first_component,
    COUNT(*) AS records
FROM analytics.v_orders_date_audit
WHERE standardized_order_date IS NULL
GROUP BY
    date_classification,
    SUBSTRING(original_order_date FROM 1 FOR 4)
ORDER BY
    date_classification,
    first_component;
-- Compare ambiguous dates with converted dates
-- using possible DD-MM-YYYY interpretations.

WITH ambiguous AS (
    SELECT
        "OrderID",
        original_order_date,
        date_classification
    FROM analytics.v_orders_date_audit
    WHERE standardized_order_date IS NULL
),
converted AS (
    SELECT
        "OrderID",
        standardized_order_date
    FROM analytics.v_orders_date_audit
    WHERE standardized_order_date IS NOT NULL
)
SELECT
    a.date_classification,
    COUNT(*) AS ambiguous_records,
    COUNT(c."OrderID") AS matching_order_dates
FROM ambiguous a
LEFT JOIN converted c
    ON c."OrderID" = a."OrderID"
GROUP BY a.date_classification
ORDER BY a.date_classification;


-- Inspect date components correctly

SELECT
    date_classification,
    SPLIT_PART(original_order_date, '-', 1) AS component_1,
    SPLIT_PART(original_order_date, '-', 2) AS component_2,
    SPLIT_PART(original_order_date, '/', 1) AS slash_component_1,
    COUNT(*) AS records
FROM analytics.v_orders_date_audit
WHERE standardized_order_date IS NULL
GROUP BY
    date_classification,
    component_1,
    component_2,
    slash_component_1
ORDER BY
    date_classification,
    component_1,
    component_2
LIMIT 50;-- Correct breakdown of ambiguous date components

SELECT
    date_classification,
    CASE
        WHEN date_classification = 'AMBIGUOUS_DASH'
        THEN SPLIT_PART(original_order_date, '-', 1)
        ELSE SPLIT_PART(original_order_date, '/', 1)
    END AS component_1,

    CASE
        WHEN date_classification = 'AMBIGUOUS_DASH'
        THEN SPLIT_PART(original_order_date, '-', 2)
        ELSE SPLIT_PART(original_order_date, '/', 2)
    END AS component_2,

    CASE
        WHEN date_classification = 'AMBIGUOUS_DASH'
        THEN SPLIT_PART(original_order_date, '-', 3)
        ELSE SPLIT_PART(original_order_date, '/', 3)
    END AS component_3,

    COUNT(*) AS records

FROM analytics.v_orders_date_audit

WHERE date_classification IN (
    'AMBIGUOUS_DASH',
    'AMBIGUOUS_SLASH'
)

GROUP BY
    date_classification,
    component_1,
    component_2,
    component_3

ORDER BY
    date_classification,
    component_3,
    component_1,
    component_2
LIMIT 60;
-- Investigate payment date formats

SELECT
    CASE
        WHEN "PaymentDate" ~ '^\d{4}-\d{2}-\d{2}$'
            THEN 'YYYY-MM-DD'
        WHEN "PaymentDate" ~ '^\d{2}/\d{2}/\d{4}$'
            THEN 'SLASH_DATE'
        WHEN "PaymentDate" ~ '^\d{2}-\d{2}-\d{4}$'
            THEN 'DASH_DATE'
        WHEN "PaymentDate" ~ '^\d{4}\.\d{2}\.\d{2}$'
            THEN 'YYYY.MM.DD'
        ELSE 'OTHER'
    END AS payment_date_format,
    COUNT(*) AS records,
    COUNT(DISTINCT "OrderID") AS unique_orders
FROM analytics.payments
GROUP BY payment_date_format
ORDER BY records DESC;


-- Inspect payment date samples

SELECT
    "OrderID",
    "PaymentDate",
    "PaymentMethod",
    "PaymentStatus"
FROM analytics.payments
WHERE "PaymentDate" IS NOT NULL
ORDER BY "OrderID"
LIMIT 30;


-- Check payment records per order

SELECT
    COUNT(*) AS payment_records,
    COUNT(DISTINCT "OrderID") AS orders_with_payments,
    COUNT(*) FILTER (
        WHERE "PaymentDate" IS NULL
    ) AS missing_payment_dates
FROM analytics.payments;
-- Compare ambiguous order-date interpretations with payment dates

WITH payment_parsed AS (
    SELECT
        "OrderID",
        CASE
            WHEN "PaymentDate" ~ '^\d{4}-\d{2}-\d{2}$'
                THEN TO_DATE("PaymentDate", 'YYYY-MM-DD')

            WHEN "PaymentDate" ~ '^\d{4}\.\d{2}\.\d{2}$'
                THEN TO_DATE("PaymentDate", 'YYYY.MM.DD')

            WHEN "PaymentDate" ~ '^\d{2}/\d{2}/\d{4}$'
                 AND SPLIT_PART("PaymentDate", '/', 1)::int > 12
                THEN TO_DATE("PaymentDate", 'DD/MM/YYYY')

            WHEN "PaymentDate" ~ '^\d{2}/\d{2}/\d{4}$'
                 AND SPLIT_PART("PaymentDate", '/', 2)::int > 12
                THEN TO_DATE("PaymentDate", 'MM/DD/YYYY')

            WHEN "PaymentDate" ~ '^\d{2}-\d{2}-\d{4}$'
                 AND SPLIT_PART("PaymentDate", '-', 1)::int > 12
                THEN TO_DATE("PaymentDate", 'DD-MM-YYYY')

            WHEN "PaymentDate" ~ '^\d{2}-\d{2}-\d{4}$'
                 AND SPLIT_PART("PaymentDate", '-', 2)::int > 12
                THEN TO_DATE("PaymentDate", 'MM-DD-YYYY')

            ELSE NULL
        END AS payment_date
    FROM analytics.payments
),

payment_by_order AS (
    SELECT
        "OrderID",
        MIN(payment_date) AS first_payment_date
    FROM payment_parsed
    WHERE payment_date IS NOT NULL
    GROUP BY "OrderID"
),

ambiguous_orders AS (
    SELECT
        "OrderID",
        original_order_date,
        date_classification,
        SPLIT_PART(
            original_order_date,
            CASE
                WHEN date_classification = 'AMBIGUOUS_DASH'
                    THEN '-'
                ELSE '/'
            END,
            1
        )::int AS part1,

        SPLIT_PART(
            original_order_date,
            CASE
                WHEN date_classification = 'AMBIGUOUS_DASH'
                    THEN '-'
                ELSE '/'
            END,
            2
        )::int AS part2,

        SPLIT_PART(
            original_order_date,
            CASE
                WHEN date_classification = 'AMBIGUOUS_DASH'
                    THEN '-'
                ELSE '/'
            END,
            3
        )::int AS year_part

    FROM analytics.v_orders_date_audit
    WHERE date_classification IN (
        'AMBIGUOUS_DASH',
        'AMBIGUOUS_SLASH'
    )
),

candidates AS (
    SELECT
        a.*,
        p.first_payment_date,

        MAKE_DATE(
            year_part, part2, part1
        ) AS candidate_dd_mm,

        MAKE_DATE(
            year_part, part1, part2
        ) AS candidate_mm_dd

    FROM ambiguous_orders a
    LEFT JOIN payment_by_order p
        ON a."OrderID" = p."OrderID"
)

SELECT
    date_classification,
    COUNT(*) AS ambiguous_orders,

    COUNT(first_payment_date) AS orders_with_reliable_payment_date,

    COUNT(*) FILTER (
        WHERE candidate_dd_mm <= first_payment_date
    ) AS dd_mm_before_payment,

    COUNT(*) FILTER (
        WHERE candidate_mm_dd <= first_payment_date
    ) AS mm_dd_before_payment,

    COUNT(*) FILTER (
        WHERE candidate_dd_mm > first_payment_date
    ) AS dd_mm_after_payment,

    COUNT(*) FILTER (
        WHERE candidate_mm_dd > first_payment_date
    ) AS mm_dd_after_payment

FROM candidates

GROUP BY date_classification
ORDER BY date_classification;