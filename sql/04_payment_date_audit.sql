CREATE OR REPLACE VIEW analytics.v_payments_date_audit AS
SELECT
    "PaymentID",
    "OrderID",
    "PaymentDate" AS original_payment_date,

    CASE
        WHEN "PaymentDate" ~ '^\d{4}-\d{2}-\d{2}$'
            THEN 'ISO_YYYY_MM_DD'

        WHEN "PaymentDate" ~ '^\d{4}\.\d{2}\.\d{2}$'
            THEN 'YYYY_MM_DD_DOT'

        WHEN "PaymentDate" ~ '^\d{2}/\d{2}/\d{4}$'
             AND SPLIT_PART("PaymentDate", '/', 1)::int > 12
            THEN 'DD_MM_YYYY_SLASH'

        WHEN "PaymentDate" ~ '^\d{2}/\d{2}/\d{4}$'
             AND SPLIT_PART("PaymentDate", '/', 2)::int > 12
            THEN 'MM_DD_YYYY_SLASH'

        WHEN "PaymentDate" ~ '^\d{2}/\d{2}/\d{4}$'
            THEN 'AMBIGUOUS_SLASH'

        WHEN "PaymentDate" ~ '^\d{2}-\d{2}-\d{4}$'
             AND SPLIT_PART("PaymentDate", '-', 1)::int > 12
            THEN 'DD_MM_YYYY_DASH'

        WHEN "PaymentDate" ~ '^\d{2}-\d{2}-\d{4}$'
             AND SPLIT_PART("PaymentDate", '-', 2)::int > 12
            THEN 'MM_DD_YYYY_DASH'

        WHEN "PaymentDate" ~ '^\d{2}-\d{2}-\d{4}$'
            THEN 'AMBIGUOUS_DASH'

        ELSE 'UNKNOWN_FORMAT'
    END AS date_classification,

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
    END AS standardized_payment_date

FROM analytics.payments;
