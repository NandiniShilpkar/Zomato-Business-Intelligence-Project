-- 1. Total and unique payment records
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT "PaymentID") AS unique_payment_ids,
    COUNT(standardized_payment_date) AS converted_dates,
    COUNT(*) FILTER (
        WHERE standardized_payment_date IS NULL
    ) AS unconverted_dates
FROM analytics.v_payments_date_audit;


-- 2. Check converted date range
SELECT
    MIN(standardized_payment_date) AS earliest_payment_date,
    MAX(standardized_payment_date) AS latest_payment_date
FROM analytics.v_payments_date_audit;


-- 3. Check round-trip consistency
SELECT
    COUNT(*) AS converted_records,
    COUNT(*) FILTER (
        WHERE
            (date_classification = 'ISO_YYYY_MM_DD'
                AND TO_CHAR(standardized_payment_date, 'YYYY-MM-DD')
                    <> original_payment_date)
            OR
            (date_classification = 'YYYY_MM_DD_DOT'
                AND TO_CHAR(standardized_payment_date, 'YYYY.MM.DD')
                    <> original_payment_date)
            OR
            (date_classification = 'DD_MM_YYYY_SLASH'
                AND TO_CHAR(standardized_payment_date, 'DD/MM/YYYY')
                    <> original_payment_date)
            OR
            (date_classification = 'MM_DD_YYYY_SLASH'
                AND TO_CHAR(standardized_payment_date, 'MM/DD/YYYY')
                    <> original_payment_date)
            OR
            (date_classification = 'DD_MM_YYYY_DASH'
                AND TO_CHAR(standardized_payment_date, 'DD-MM-YYYY')
                    <> original_payment_date)
    ) AS round_trip_mismatches
FROM analytics.v_payments_date_audit
WHERE standardized_payment_date IS NOT NULL;