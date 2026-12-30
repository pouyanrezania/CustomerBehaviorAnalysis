-- Add up the items before counting purchases.
WITH baskets AS (
    SELECT order_id, SUM(cents) AS amount
    FROM order_items
    GROUP BY order_id
), purchases AS (
    SELECT customer_unique_id AS buyer,
           DATE(order_purchase_timestamp) AS day, amount
    FROM orders
    JOIN customers USING (customer_id)
    JOIN baskets USING (order_id)
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_purchase_timestamp >= '2017-01-01'
      AND order_purchase_timestamp < '2018-09-01'
)
SELECT buyer,
       CAST(JULIANDAY('2018-09-01') - JULIANDAY(MAX(day)) AS INTEGER) AS recency,
       COUNT(*) AS frequency,
       SUM(amount) / 100.0 AS spend
FROM purchases
GROUP BY buyer
ORDER BY buyer;
