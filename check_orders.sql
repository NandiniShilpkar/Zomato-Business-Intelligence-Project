SELECT "OrderStatus",
       COUNT(*) AS total_orders
FROM analytics.orders
GROUP BY "OrderStatus"
ORDER BY total_orders DESC;

SELECT "OrderDate",
       COUNT(*)
FROM analytics.orders
GROUP BY "OrderDate"
ORDER BY COUNT(*) DESC
LIMIT 15;

SELECT
    COUNT(*) AS total_orders,
    COUNT("FinalAmount") AS valid_amounts,
    SUM("FinalAmount") AS total_amount,
    AVG("FinalAmount") AS average_amount,
    COUNT(*) FILTER (
        WHERE "FinalAmount" IS NULL
    ) AS missing_amounts
FROM analytics.orders;