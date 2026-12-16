
-- ============================================================
-- PHASE 14: BASELINE DELIVERY-TIME DATASET
-- Source: analytics.orders
-- Prediction point: Customer places order (Option A)
-- ============================================================

-- 1. Validate the candidate cohort before exporting.
DO $$
DECLARE
    v_total BIGINT;
    v_unique BIGINT;
    v_missing_target BIGINT;
    v_missing_time BIGINT;
    v_invalid_time BIGINT;
    v_nonpositive_target BIGINT;
BEGIN
    SELECT
        COUNT(*),
        COUNT(DISTINCT "OrderID"),
        COUNT(*) FILTER (WHERE "DeliveryTimeMinutes" IS NULL),
        COUNT(*) FILTER (WHERE "OrderTime" IS NULL),
        COUNT(*) FILTER (
            WHERE "OrderTime" IS NOT NULL
              AND "OrderTime" !~ '^([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9])?$'
        ),
        COUNT(*) FILTER (
            WHERE "DeliveryTimeMinutes" IS NOT NULL
              AND "DeliveryTimeMinutes" <= 0
        )
    INTO
        v_total, v_unique, v_missing_target,
        v_missing_time, v_invalid_time, v_nonpositive_target
    FROM analytics.orders
    WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
      AND "DeliveryTimeMinutes" > 0;

    RAISE NOTICE 'Candidate rows: %', v_total;
    RAISE NOTICE 'Unique OrderIDs: %', v_unique;
    RAISE NOTICE 'Missing targets: %', v_missing_target;
    RAISE NOTICE 'Missing order times: %', v_missing_time;
    RAISE NOTICE 'Invalid order times: %', v_invalid_time;
    RAISE NOTICE 'Non-positive targets: %', v_nonpositive_target;

    IF v_total <> 13426 THEN
        RAISE EXCEPTION 'Expected 13426 candidate rows, found %', v_total;
    END IF;

    IF v_unique <> v_total THEN
        RAISE EXCEPTION 'Duplicate or missing OrderIDs detected.';
    END IF;

    IF v_missing_target <> 0 OR v_missing_time <> 0
       OR v_invalid_time <> 0 OR v_nonpositive_target <> 0 THEN
        RAISE EXCEPTION 'Dataset validation failed. Export cancelled.';
    END IF;
END $$;

-- 2. Export only approved baseline columns.
\copy (SELECT "OrderID", EXTRACT(HOUR FROM "OrderTime"::time)::INTEGER AS "OrderHour", EXTRACT(MINUTE FROM "OrderTime"::time)::INTEGER AS "OrderMinute", "DeliveryTimeMinutes"::INTEGER AS "DeliveryTimeMinutes" FROM analytics.orders WHERE "OrderStatus" IN ('Delivered', 'Delivered Late') AND "DeliveryTimeMinutes" > 0 ORDER BY "OrderID") TO 'data/ml/baseline_delivery_time.csv' WITH (FORMAT CSV, HEADER TRUE);

-- 3. Export confirmation.
SELECT
    COUNT(*) AS candidate_rows,
    COUNT(DISTINCT "OrderID") AS unique_orders,
    MIN("DeliveryTimeMinutes") AS minimum_minutes,
    PERCENTILE_CONT(0.50) WITHIN GROUP (
        ORDER BY "DeliveryTimeMinutes"
    ) AS median_minutes,
    PERCENTILE_CONT(0.95) WITHIN GROUP (
        ORDER BY "DeliveryTimeMinutes"
    ) AS p95_minutes,
    MAX("DeliveryTimeMinutes") AS maximum_minutes
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 0;
