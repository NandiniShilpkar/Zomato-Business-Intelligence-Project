
-- ============================================================
-- PHASE 17: SOURCE VERIFICATION OF EXTREME DELIVERY TIMES
-- No source data modifications.
-- ============================================================

-- Export all candidate records above 120 minutes with
-- their original order attributes for investigation.

\copy (SELECT "OrderID", "OrderStatus", "DeliveryTimeMinutes", "OrderDate", "OrderTime", "CustomerID", "RestaurantID", "DeliveryPartnerID" FROM analytics.orders WHERE "OrderStatus" IN ('Delivered', 'Delivered Late') AND "DeliveryTimeMinutes" > 120 ORDER BY "DeliveryTimeMinutes" DESC, "OrderID") TO 'data/reports/extreme_records_source_audit.csv' WITH (FORMAT CSV, HEADER TRUE);

-- Verify the exported population by status and duration range.
SELECT
    "OrderStatus",
    COUNT(*) AS record_count,
    MIN("DeliveryTimeMinutes") AS minimum_minutes,
    MAX("DeliveryTimeMinutes") AS maximum_minutes,
    ROUND(AVG("DeliveryTimeMinutes")::numeric, 2) AS average_minutes
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 120
GROUP BY "OrderStatus"
ORDER BY "OrderStatus";

-- Check the exact number of records in each interval.
SELECT
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" BETWEEN 121 AND 180
    ) AS records_121_180,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" BETWEEN 181 AND 240
    ) AS records_181_240,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" BETWEEN 241 AND 300
    ) AS records_241_300,
    COUNT(*) FILTER (
        WHERE "DeliveryTimeMinutes" > 300
    ) AS records_above_300
FROM analytics.orders
WHERE "OrderStatus" IN ('Delivered', 'Delivered Late')
  AND "DeliveryTimeMinutes" > 120;
