-- Give each observed buyer 90 days after the first recorded purchase.
WITH purchases AS (
  SELECT customer_unique_id AS buyer, DATE(order_purchase_timestamp) AS day
  FROM orders JOIN customers USING (customer_id)
  WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL
    AND order_purchase_timestamp >= '2017-01-01' AND order_purchase_timestamp < '2018-09-01'
    AND order_id IN (SELECT order_id FROM order_items)
), first_days AS (
  SELECT buyer, day, MIN(day) OVER (PARTITION BY buyer) AS first_day FROM purchases
), visits AS (
  SELECT buyer, first_day,
    MAX(CASE WHEN day>first_day AND day<=DATE(first_day,'+90 days') THEN 1 ELSE 0 END) AS returned
  FROM first_days
  WHERE first_day<='2018-05-31'
  GROUP BY buyer,first_day
)
SELECT SUBSTR(first_day,1,7) AS cohort, COUNT(*) AS buyers, SUM(returned) AS returned,
       ROUND(100.0*AVG(returned),2) AS rate_pct
FROM visits GROUP BY cohort ORDER BY cohort
