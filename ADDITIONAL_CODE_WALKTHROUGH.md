# Additional code walkthroughs — Python and SQL

These notes follow the **current source files**. I use them to practice explaining what I wrote, why a step matters, and what could go wrong. Each table follows physical source lines, including comments and multiline statements. Lines that continue a statement should be read together.

## Interview explanation

**How did I build the analysis?** I started with the source tables and their keys, prepared the fields needed for the question, checked totals or dates, compared the results with a baseline where relevant, and exported the outputs for review.

**Why did I use both Python and SQL?** Python helps me load files, check inputs, automate the process and evaluate models. SQL makes joins, aggregations, ranking and reconciliation easier to audit.

**How do I know the numbers are trustworthy?** I check row counts, missing data, time cutoffs, grouping levels, and source-to-report totals. I also describe what the available data cannot prove.

## [rfm.sql](rfm.sql)

**Interview prompt:** What does this file contribute? I would explain its role in the workflow, then walk through the key joins, filters, checks, and output statements below.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Add up the items before counting purchases.` | This SQL comment explains the purpose of the next query section. |
| 2 | `WITH baskets AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 3 | `    SELECT order_id, SUM(cents) AS amount` | Selects the fields and calculated measures required by the report. |
| 4 | `    FROM order_items` | Sets the source table for this query step. |
| 5 | `    GROUP BY order_id` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 6 | `), purchases AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 7 | `    SELECT customer_unique_id AS buyer,` | Selects the fields and calculated measures required by the report. |
| 8 | `           DATE(order_purchase_timestamp) AS day, amount` | Converts or compares dates to calculate a period or apply a time-window rule. |
| 9 | `    FROM orders` | Sets the source table for this query step. |
| 10 | `    JOIN customers USING (customer_id)` | Combines matching records using the stated key; the relationship must be checked for duplicate rows. |
| 11 | `    JOIN baskets USING (order_id)` | Combines matching records using the stated key; the relationship must be checked for duplicate rows. |
| 12 | `    WHERE order_status = 'delivered'` | Applies a business rule or date filter to limit which records count. |
| 13 | `      AND order_delivered_customer_date IS NOT NULL` | Applies a business rule or date filter to limit which records count. |
| 14 | `      AND order_purchase_timestamp &gt;= '2017-01-01'` | Applies a business rule or date filter to limit which records count. |
| 15 | `      AND order_purchase_timestamp &lt; '2018-09-01'` | Applies a business rule or date filter to limit which records count. |
| 16 | `)` | Closes the preceding SQL expression or CTE. |
| 17 | `SELECT buyer,` | Selects the fields and calculated measures required by the report. |
| 18 | `       CAST(JULIANDAY('2018-09-01') - JULIANDAY(MAX(day)) AS INTEGER) AS recency,` | Converts or compares dates to calculate a period or apply a time-window rule. |
| 19 | `       COUNT(*) AS frequency,` | Counts records or nonmissing observations; the denominator matters for interpreting rates. |
| 20 | `       SUM(amount) / 100.0 AS spend` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 21 | `FROM purchases` | Sets the source table for this query step. |
| 22 | `GROUP BY buyer` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 23 | `ORDER BY buyer;` | Sorts the output to make the results easier to inspect or rank. |
| 24 | ` ` | Spacing separates the next logical step. |

## [followup.sql](followup.sql)

**Interview prompt:** What does this file contribute? I would explain its role in the workflow, then walk through the key joins, filters, checks, and output statements below.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Give each observed buyer 90 days after the first recorded purchase.` | This SQL comment explains the purpose of the next query section. |
| 2 | `WITH purchases AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 3 | `  SELECT customer_unique_id AS buyer, DATE(order_purchase_timestamp) AS day` | Selects the fields and calculated measures required by the report. |
| 4 | `  FROM orders JOIN customers USING (customer_id)` | Sets the source table for this query step. |
| 5 | `  WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL` | Applies a business rule or date filter to limit which records count. |
| 6 | `    AND order_purchase_timestamp &gt;= '2017-01-01' AND order_purchase_timestamp &lt; '2018-09-01'` | Applies a business rule or date filter to limit which records count. |
| 7 | `    AND order_id IN (SELECT order_id FROM order_items)` | Applies a business rule or date filter to limit which records count. |
| 8 | `), first_days AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 9 | `  SELECT buyer, day, MIN(day) OVER (PARTITION BY buyer) AS first_day FROM purchases` | Selects the fields and calculated measures required by the report. |
| 10 | `), visits AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 11 | `  SELECT buyer, first_day,` | Selects the fields and calculated measures required by the report. |
| 12 | `    MAX(CASE WHEN day&gt;first_day AND day&lt;=DATE(first_day,'+90 days') THEN 1 ELSE 0 END) AS returned` | Uses conditional logic so the calculation reflects the business definition. |
| 13 | `  FROM first_days` | Sets the source table for this query step. |
| 14 | `  WHERE first_day&lt;='2018-05-31'` | Applies a business rule or date filter to limit which records count. |
| 15 | `  GROUP BY buyer,first_day` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 16 | `)` | Closes the preceding SQL expression or CTE. |
| 17 | `SELECT SUBSTR(first_day,1,7) AS cohort, COUNT(*) AS buyers, SUM(returned) AS returned,` | Selects the fields and calculated measures required by the report. |
| 18 | `       ROUND(100.0*AVG(returned),2) AS rate_pct` | Rounds the reported metric for presentation, after the underlying calculation. |
| 19 | `FROM visits GROUP BY cohort ORDER BY cohort` | Sets the source table for this query step. |
| 20 | ` ` | Spacing separates the next logical step. |

## Questions I should be ready to answer

**Why not trust a successful run by itself?** Because a script can run without errors and still join records incorrectly, use a future date, or calculate a misleading denominator.

**What would you do with a new dataset?** I would inspect its schema and row counts, verify the keys and date definitions, rerun the checks, and compare outputs before interpreting any result.

**What is the main limitation?** The dataset and the chosen aggregation or training window determine which conclusions are supported. A dashboard is a summary, not independent proof of causation.
