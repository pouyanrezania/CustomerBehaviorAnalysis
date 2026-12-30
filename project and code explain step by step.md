# Project and Code Explain Step by Step

This document describes the project workflow and explains the code in the repository. Line numbers refer to the linked source files. For multiline statements, the explanation should be read together with the surrounding lines.

## Project overview

I loaded Olist tables into SQLite, built customer-level purchase history, transformed RFM features and compared four K-means groups.

## Main technical decision

I used the stable customer identifier instead of an order-specific ID, and I kept monetary totals in cents during SQL aggregation.

## Project workflow

1. Read Olist orders, customers and items directly from the original ZIP.
2. Convert item prices to integer cents before SQL aggregation to avoid unnecessary floating-point currency differences.
3. Aggregate items to one order in `rfm.sql` before counting purchases.
4. Use `customer_unique_id` as the buyer key because order-level customer IDs can change across purchases.
5. Calculate recency, frequency and spend; apply `log1p`, standardize, then fit four exploratory K-means groups.
6. Use `followup.sql` to measure repeat purchases only for buyers with a full 90-day observation window.

## Key code decisions

- `df["cents"]`: Store money as integer cents before summing orders; this avoids small floating-point discrepancies.
- `np.log1p(`: Compresses very large spending and frequency values before scaling so extreme buyers dominate less.
- `StandardScaler().fit_transform`: Puts recency, frequency and spend on comparable scales before distance-based clustering.
- `KMeans(n_clusters=4`: Four clusters are an exploratory segmentation choice, not evidence that four is an optimal business grouping.
- `customer_unique_id AS buyer`: A stable buyer key is necessary to recognize purchases made by the same person on different orders.
- `first_day<='2018-05-31'`: Excludes buyers without a complete 90-day follow-up before the data cutoff.

## Main source file: `customer_analysis.py`

The table follows the source file in order and keeps the original line numbers. Empty lines and closing punctuation are omitted; read multiline expressions together.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Build customer-level RFM segments from an Olist Kaggle zip."""` | States the purpose of this script or function for readers of the source. |
| 3 | `import sqlite3` | Makes sqlite3 available from the installed Python package for the operations in this script. |
| 4 | `import sys` | Makes sys available from the installed Python package for the operations in this script. |
| 5 | `import zipfile` | Makes zipfile available from the installed Python package for the operations in this script. |
| 6 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 8 | `import pandas as pd` | Makes pandas as pd available from the installed Python package for the operations in this script. |
| 9 | `from sklearn.cluster import KMeans` | Groups customers by transformed recency, frequency and spending; four groups are exploratory. |
| 10 | `from sklearn.preprocessing import StandardScaler` | Standardizes the three RFM measures before distance-based clustering. |
| 11 | `import numpy as np` | Makes numpy as np available from the installed Python package for the operations in this script. |
| 13 | `root = Path(__file__).resolve().parent` | Stores Path(__file__).resolve().parent in root; this value is used by the following analysis step. |
| 14 | `tables = {` | Stores { in tables; this value is used by the following analysis step. |
| 15 | `    "orders": [` | Specifies "orders": [ as an input field, configuration value, or output label for the surrounding statement. |
| 16 | `        "order_id",` | Specifies "order_id" as an input field, configuration value, or output label for the surrounding statement. |
| 17 | `        "customer_id",` | Specifies "customer_id" as an input field, configuration value, or output label for the surrounding statement. |
| 18 | `        "order_status",` | Specifies "order_status" as an input field, configuration value, or output label for the surrounding statement. |
| 19 | `        "order_purchase_timestamp",` | Specifies "order_purchase_timestamp" as an input field, configuration value, or output label for the surrounding statement. |
| 20 | `        "order_delivered_customer_date",` | Specifies "order_delivered_customer_date" as an input field, configuration value, or output label for the surrounding statement. |
| 22 | `    "customers": ["customer_id", "customer_unique_id"],` | Uses the stable buyer identifier; the order-level customer ID can differ for repeat purchases. |
| 23 | `    "order_items": ["order_id", "price"],` | Specifies "order_items": ["order_id", "price"] as an input field, configuration value, or output label for the surrounding statement. |
| 27 | `def read_tables(db, archive):` | Defines read_tables as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 28 | `    with zipfile.ZipFile(archive) as z:` | Uses a context manager for zipfile.ZipFile(archive) as z so the file or database resource is released after this block. |
| 29 | `        for table, columns in tables.items():` | Repeats the following operation for each table, columns taken from tables.items(). |
| 30 | `            with z.open("olist_" + table + "_dataset.csv") as f:` | Uses a context manager for z.open("olist_" + table + "_dataset.csv") as f so the file or database resource is released after this block. |
| 31 | `                df = pd.read_csv(f, usecols=columns)` | Reads the selected CSV columns into a pandas table, keeping source loading separate from transformations. |
| 32 | `            if table == "order_items":` | Runs the following block only when table == "order_items" is true. |
| 33 | `                # Work in cents so the totals stay exact.` | Work in cents so the totals stay exact. This documents the choice immediately below. |
| 34 | `                df["cents"] = (100 * df.price).round().astype(int)` | Converts prices to integer cents before aggregation to reduce currency rounding issues. |
| 35 | `            df.to_sql(table, db, index=False)` | Copies source records into SQLite for relational calculations. |
| 38 | `def segment(customers):` | Defines segment as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 39 | `    features = ["recency", "frequency", "spend"]` | Stores ["recency", "frequency", "spend"] in features; this value is used by the following analysis step. |
| 40 | `    # Reduce the influence of very large baskets before scaling.` | Reduce the influence of very large baskets before scaling. This documents the choice immediately below. |
| 41 | `    logged = np.log1p(customers[features])` | Compresses high-spend outliers while allowing zero-valued inputs. |
| 42 | `    x = StandardScaler().fit_transform(logged)` | Standardizes the three RFM measures before distance-based clustering. |
| 43 | `    model = KMeans(n_clusters=4, random_state=42, n_init=10)` | Groups customers by transformed recency, frequency and spending; four groups are exploratory. |
| 44 | `    customers["cluster"] = model.fit_predict(x)` | Stores model.fit_predict(x) in customers["cluster"]; this value is used by the following analysis step. |
| 45 | `    customers["repeat"] = customers.frequency &gt; 1` | Separately identifies repeat buyers, making it possible to check what clustering adds beyond a simple flag. |
| 46 | `    profile = customers.groupby("cluster").agg(` | Groups observations at the reporting level required by the question. |
| 47 | `        buyers=("frequency", "size"),` | Stores ("frequency", "size"), in buyers; this value is used by the following analysis step. |
| 48 | `        orders=("frequency", "sum"),` | Stores ("frequency", "sum"), in orders; this value is used by the following analysis step. |
| 49 | `        median_days=("recency", "median"),` | Stores ("recency", "median"), in median_days; this value is used by the following analysis step. |
| 50 | `        median_spend=("spend", "median"),` | Stores ("spend", "median"), in median_spend; this value is used by the following analysis step. |
| 51 | `        repeat_share=("repeat", "mean"),` | Stores ("repeat", "mean"), in repeat_share; this value is used by the following analysis step. |
| 52 | `        sales=("spend", "sum"),` | Stores ("spend", "sum"), in sales; this value is used by the following analysis step. |
| 54 | `    return profile.sort_values("median_days")` | Returns profile.sort_values("median_days") to the caller rather than storing it in a global variable. |
| 57 | `if __name__ == "__main__":` | Runs the following block only when __name__ == "__main__" is true. |
| 58 | `    if len(sys.argv) != 2:` | Runs the following block only when len(sys.argv) != 2 is true. |
| 59 | `        sys.exit("Run python3 customer_analysis.py path/to/olist.zip")` | Executes or configures sys.exit("Run python3 customer_analysis.py path/to/olist.zip") within the current processing step. |
| 60 | `    with sqlite3.connect(":memory:") as db:` | Uses a context manager for sqlite3.connect(":memory:") as db so the file or database resource is released after this block. |
| 61 | `        read_tables(db, sys.argv[1])` | Executes or configures read_tables(db, sys.argv[1]) within the current processing step. |
| 62 | `        customers = pd.read_sql_query((root / "rfm.sql").read_text(), db)` | Stores pd.read_sql_query((root / "rfm.sql").read_text(), db) in customers; this value is used by the following analysis step. |
| 63 | `        assert customers.buyer.is_unique` | Fails early if customers.buyer.is_unique is false, preventing an unexpected input from silently reaching the report. |
| 64 | `        assert customers.frequency.sum() == 96203, "Expected the original Olist archive"` | Fails early if customers.frequency.sum() == 96203, "Expected the original Olist archive" is false, preventing an unexpected input from silently reaching the report. |
| 65 | `        profile = segment(customers)` | Stores segment(customers) in profile; this value is used by the following analysis step. |
| 66 | `        assert profile.buyers.sum() == len(customers)` | Fails early if profile.buyers.sum() == len(customers) is false, preventing an unexpected input from silently reaching the report. |
| 67 | `        assert round(profile.sales.sum(), 2) == 13179777.95` | Fails early if round(profile.sales.sum(), 2) == 13179777.95 is false, preventing an unexpected input from silently reaching the report. |
| 68 | `        profile.to_csv(root / "segments.csv", float_format="%.4f")` | Exports the resulting table as CSV so the calculation can be checked independently. |
| 69 | `        print(profile.round(3).to_string())` | Rounds the stated measure at this step; the precision should match the reporting unit. |
| 70 | `        print("Customers:", len(customers), "Repeat buyers:", customers.repeat.sum())` | Totals the specified observations after the current filter or grouping. |
| 71 | `        followup = pd.read_sql_query((root / "followup.sql").read_text(), db)` | Stores pd.read_sql_query((root / "followup.sql").read_text(), db) in followup; this value is used by the following analysis step. |
| 72 | `        assert len(followup) == 17 and (followup.returned &lt;= followup.buyers).all()` | Fails early if len(followup) == 17 and (followup.returned <= followup.buyers).all() is false, preventing an unexpected input from silently reaching the report. |
| 73 | `        followup.to_csv(root / "followup.csv", index=False)` | Exports the resulting table as CSV so the calculation can be checked independently. |
| 74 | `        print("90-day follow-up:", followup.buyers.sum(), followup.returned.sum())` | Totals the specified observations after the current filter or grouping. |


## Supporting Python and SQL files

## [rfm.sql](rfm.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Add up the items before counting purchases.` | Add up the items before counting purchases. This comment states the rule for the following query. |
| 2 | `WITH baskets AS (` | Starts named intermediate queries so aggregation and filtering can be separated. |
| 3 | `    SELECT order_id, SUM(cents) AS amount` | Aggregates line-item amounts into one order total before customer-level aggregation. |
| 4 | `    FROM order_items` | Identifies the source relation for the selected fields. |
| 5 | `    GROUP BY order_id` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 6 | `), purchases AS (` | Adds the specified SQL expression or clause to the current query; its effect depends on the selected grouping and join keys. |
| 7 | `    SELECT customer_unique_id AS buyer,` | Uses the stable buyer identifier; the order-level customer ID can differ for repeat purchases. |
| 8 | `           DATE(order_purchase_timestamp) AS day, amount` | Converts or extracts date components for time-based grouping or eligibility. |
| 9 | `    FROM orders` | Identifies the source relation for the selected fields. |
| 10 | `    JOIN customers USING (customer_id)` | Combines the source relations using the stated key; join cardinality must be checked. |
| 11 | `    JOIN baskets USING (order_id)` | Combines the source relations using the stated key; join cardinality must be checked. |
| 12 | `    WHERE order_status = 'delivered'` | Restricts the eligible records according to the stated business and date rules. |
| 13 | `      AND order_delivered_customer_date IS NOT NULL` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 14 | `      AND order_purchase_timestamp &gt;= '2017-01-01'` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 15 | `      AND order_purchase_timestamp &lt; '2018-09-01'` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 17 | `SELECT buyer,` | Chooses the reporting fields and calculations for this query stage. |
| 18 | `       CAST(JULIANDAY('2018-09-01') - JULIANDAY(MAX(day)) AS INTEGER) AS recency,` | Measures recency as days between the reference date and last observed purchase. |
| 19 | `       COUNT(*) AS frequency,` | Counts the specified records or non-null values for the reporting denominator. |
| 20 | `       SUM(amount) / 100.0 AS spend` | Sums the stated measure within the current group; the join grain must be correct first. |
| 21 | `FROM purchases` | Identifies the source relation for the selected fields. |
| 22 | `GROUP BY buyer` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 23 | `ORDER BY buyer;` | Makes output ordering deterministic or sets the ranking priority. |

## [followup.sql](followup.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Give each observed buyer 90 days after the first recorded purchase.` | Give each observed buyer 90 days after the first recorded purchase. This comment states the rule for the following query. |
| 2 | `WITH purchases AS (` | Starts named intermediate queries so aggregation and filtering can be separated. |
| 3 | `  SELECT customer_unique_id AS buyer, DATE(order_purchase_timestamp) AS day` | Uses the stable buyer identifier; the order-level customer ID can differ for repeat purchases. |
| 4 | `  FROM orders JOIN customers USING (customer_id)` | Identifies the source relation for the selected fields. |
| 5 | `  WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL` | Restricts the eligible records according to the stated business and date rules. |
| 6 | `    AND order_purchase_timestamp &gt;= '2017-01-01' AND order_purchase_timestamp &lt; '2018-09-01'` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 7 | `    AND order_id IN (SELECT order_id FROM order_items)` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 8 | `), first_days AS (` | Adds the specified SQL expression or clause to the current query; its effect depends on the selected grouping and join keys. |
| 9 | `  SELECT buyer, day, MIN(day) OVER (PARTITION BY buyer) AS first_day FROM purchases` | Chooses the reporting fields and calculations for this query stage. |
| 10 | `), visits AS (` | Adds the specified SQL expression or clause to the current query; its effect depends on the selected grouping and join keys. |
| 11 | `  SELECT buyer, first_day,` | Chooses the reporting fields and calculations for this query stage. |
| 12 | `    MAX(CASE WHEN day&gt;first_day AND day&lt;=DATE(first_day,'+90 days') THEN 1 ELSE 0 END) AS returned` | Applies a conditional business rule, including which rows contribute to the measure. |
| 13 | `  FROM first_days` | Identifies the source relation for the selected fields. |
| 14 | `  WHERE first_day&lt;='2018-05-31'` | Limits cohorts to buyers who have the full 90-day follow-up period. |
| 15 | `  GROUP BY buyer,first_day` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 17 | `SELECT SUBSTR(first_day,1,7) AS cohort, COUNT(*) AS buyers, SUM(returned) AS returned,` | Chooses the reporting fields and calculations for this query stage. |
| 18 | `       ROUND(100.0*AVG(returned),2) AS rate_pct` | Adds the specified SQL expression or clause to the current query; its effect depends on the selected grouping and join keys. |
| 19 | `FROM visits GROUP BY cohort ORDER BY cohort` | Identifies the source relation for the selected fields. |



## Notes on interpretation

The code explanations describe the implementation, not proof of model generalization or business impact. Results should be interpreted using the documented data sources, validation approach, and limitations in [README](README.md).
