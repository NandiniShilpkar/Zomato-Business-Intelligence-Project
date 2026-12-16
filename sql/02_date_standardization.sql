
-- =====================================================
-- ZOMATO BUSINESS INTELLIGENCE
-- 02: SAFE ORDER DATE STANDARDIZATION
-- =====================================================

CREATE OR REPLACE VIEW analytics.v_orders_date_audit AS

WITH date_parts AS (
    SELECT
        "OrderID",
        "OrderDate" AS original_order_date,
        "OrderStatus",
        "FinalAmount",
        SPLIT_PART("OrderDate", '/', 1) AS slash_first,
        SPLIT_PART("OrderDate", '/', 2) AS slash_second,
        SPLIT_PART("OrderDate", '-', 1) AS dash_first,
        SPLIT_PART("OrderDate", '-', 2) AS dash_second
    FROM analytics.orders
),

classified AS (
    SELECT
        *,
        CASE
            WHEN original_order_date ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
                THEN 'ISO_YYYY_MM_DD'

            WHEN original_order_date ~ '^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$'
                THEN 'YYYY_MM_DD_DOT'

            WHEN original_order_date ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
                 AND dash_first::int > 12
                THEN 'DD_MM_YYYY_DASH'

            WHEN original_order_date ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
                 AND dash_second::int > 12
                THEN 'MM_DD_YYYY_DASH'

            WHEN original_order_date ~ '^[0-9]{2}-[0-9]{2}-[0-9]{4}$'
                THEN 'AMBIGUOUS_DASH'

            WHEN original_order_date ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                 AND slash_first::int > 12
                THEN 'DD_MM_YYYY_SLASH'

            WHEN original_order_date ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                 AND slash_second::int > 12
                THEN 'MM_DD_YYYY_SLASH'

            WHEN original_order_date ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                THEN 'AMBIGUOUS_SLASH'

            ELSE 'UNRECOGNIZED'
        END AS date_classification
    FROM date_parts
)

SELECT
    "OrderID",
    original_order_date,
    "OrderStatus",
    "FinalAmount",
    date_classification,

    CASE
        WHEN date_classification = 'ISO_YYYY_MM_DD'
            THEN TO_DATE(original_order_date, 'YYYY-MM-DD')

        WHEN date_classification = 'YYYY_MM_DD_DOT'
            THEN TO_DATE(original_order_date, 'YYYY.MM.DD')

        WHEN date_classification = 'DD_MM_YYYY_DASH'
            THEN TO_DATE(original_order_date, 'DD-MM-YYYY')

        WHEN date_classification = 'DD_MM_YYYY_SLASH'
            THEN TO_DATE(original_order_date, 'DD/MM/YYYY')

        WHEN date_classification = 'MM_DD_YYYY_SLASH'
            THEN TO_DATE(original_order_date, 'MM/DD/YYYY')

        ELSE NULL
    END AS standardized_order_date

FROM classified;
