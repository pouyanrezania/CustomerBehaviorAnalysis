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

The table follows the actual file **line by line**, including imports, comments and lines that continue a longer expression. For multiline Python statements, read adjacent rows together. Explanations describe what the code does and why that operation belongs in the analysis.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Build customer-level RFM segments from an Olist Kaggle zip."""` | Module or function description, included to explain the purpose of this code. |
| 2 | ` ` | Blank line separating logical steps for readability. |
| 3 | `import sqlite3` | Imports sqlite3 for the data-processing or program operations used below. |
| 4 | `import sys` | Imports sys for the data-processing or program operations used below. |
| 5 | `import zipfile` | Imports zipfile for the data-processing or program operations used below. |
| 6 | `from pathlib import Path` | Imports Path from pathlib so this script can use those functions or models. |
| 7 | ` ` | Blank line separating logical steps for readability. |
| 8 | `import pandas as pd` | Imports pandas as pd for the data-processing or program operations used below. |
| 9 | `from sklearn.cluster import KMeans` | Imports KMeans from sklearn.cluster so this script can use those functions or models. |
| 10 | `from sklearn.preprocessing import StandardScaler` | Imports StandardScaler from sklearn.preprocessing so this script can use those functions or models. |
| 11 | `import numpy as np` | Imports numpy as np for the data-processing or program operations used below. |
| 12 | ` ` | Blank line separating logical steps for readability. |
| 13 | `root = Path(__file__).resolve().parent` | Assigns the expression Path(__file__).resolve().parent to root; this prepares a value used by the next analysis step. |
| 14 | `tables = {` | Assigns the expression { to tables; this prepares a value used by the next analysis step. |
| 15 | `    "orders": [` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 16 | `        "order_id",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 17 | `        "customer_id",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 18 | `        "order_status",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 19 | `        "order_purchase_timestamp",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 20 | `        "order_delivered_customer_date",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 21 | `    ],` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 22 | `    "customers": ["customer_id", "customer_unique_id"],` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 23 | `    "order_items": ["order_id", "price"],` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 24 | `}` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 25 | ` ` | Blank line separating logical steps for readability. |
| 26 | ` ` | Blank line separating logical steps for readability. |
| 27 | `def read_tables(db, archive):` | Starts the read_tables helper function; its following indented lines implement this step. |
| 28 | `    with zipfile.ZipFile(archive) as z:` | Opens a managed context for zipfile.ZipFile(archive) as z; Python closes or cleans it up when the block ends. |
| 29 | `        for table, columns in tables.items():` | Loops over tables.items(), assigning each item to table, columns so the same operation runs for every item. |
| 30 | `            with z.open("olist_" + table + "_dataset.csv") as f:` | Opens a managed context for z.open("olist_" + table + "_dataset.csv") as f; Python closes or cleans it up when the block ends. |
| 31 | `                df = pd.read_csv(f, usecols=columns)` | Reads the specified CSV into df for analysis. |
| 32 | `            if table == "order_items":` | Checks table == "order_items"; the following indented lines run only when the condition is true. |
| 33 | `                # Work in cents so the totals stay exact.` | Documents the reason for the next operation:  |
| 34 | `                df["cents"] = (100 * df.price).round().astype(int)` | Store money as integer cents before summing orders; this avoids small floating-point discrepancies. |
| 35 | `            df.to_sql(table, db, index=False)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 36 | ` ` | Blank line separating logical steps for readability. |
| 37 | ` ` | Blank line separating logical steps for readability. |
| 38 | `def segment(customers):` | Starts the segment helper function; its following indented lines implement this step. |
| 39 | `    features = ["recency", "frequency", "spend"]` | Assigns the expression ["recency", "frequency", "spend"] to features; this prepares a value used by the next analysis step. |
| 40 | `    # Reduce the influence of very large baskets before scaling.` | Documents the reason for the next operation:  |
| 41 | `    logged = np.log1p(customers[features])` | Compresses very large spending and frequency values before scaling so extreme buyers dominate less. |
| 42 | `    x = StandardScaler().fit_transform(logged)` | Puts recency, frequency and spend on comparable scales before distance-based clustering. |
| 43 | `    model = KMeans(n_clusters=4, random_state=42, n_init=10)` | Four clusters are an exploratory segmentation choice, not evidence that four is an optimal business grouping. |
| 44 | `    customers["cluster"] = model.fit_predict(x)` | Creates or updates column "cluster" in customers using model.fit_predict(x). |
| 45 | `    customers["repeat"] = customers.frequency &gt; 1` | Creates or updates column "repeat" in customers using customers.frequency > 1. |
| 46 | `    profile = customers.groupby("cluster").agg(` | Groups records into meaningful categories and stores the grouped result in profile. |
| 47 | `        buyers=("frequency", "size"),` | Assigns the expression ("frequency", "size"), to buyers; this prepares a value used by the next analysis step. |
| 48 | `        orders=("frequency", "sum"),` | Assigns the expression ("frequency", "sum"), to orders; this prepares a value used by the next analysis step. |
| 49 | `        median_days=("recency", "median"),` | Assigns the expression ("recency", "median"), to median_days; this prepares a value used by the next analysis step. |
| 50 | `        median_spend=("spend", "median"),` | Assigns the expression ("spend", "median"), to median_spend; this prepares a value used by the next analysis step. |
| 51 | `        repeat_share=("repeat", "mean"),` | Assigns the expression ("repeat", "mean"), to repeat_share; this prepares a value used by the next analysis step. |
| 52 | `        sales=("spend", "sum"),` | Assigns the expression ("spend", "sum"), to sales; this prepares a value used by the next analysis step. |
| 53 | `    )` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 54 | `    return profile.sort_values("median_days")` | Returns profile.sort_values("median_days") to the caller as the result of this helper. |
| 55 | ` ` | Blank line separating logical steps for readability. |
| 56 | ` ` | Blank line separating logical steps for readability. |
| 57 | `if __name__ == "__main__":` | Checks __name__ == "__main__"; the following indented lines run only when the condition is true. |
| 58 | `    if len(sys.argv) != 2:` | Checks len(sys.argv) != 2; the following indented lines run only when the condition is true. |
| 59 | `        sys.exit("Run python3 customer_analysis.py path/to/olist.zip")` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 60 | `    with sqlite3.connect(":memory:") as db:` | Opens a managed context for sqlite3.connect(":memory:") as db; Python closes or cleans it up when the block ends. |
| 61 | `        read_tables(db, sys.argv[1])` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 62 | `        customers = pd.read_sql_query((root / "rfm.sql").read_text(), db)` | Assigns the expression pd.read_sql_query((root / "rfm.sql").read_text(), db) to customers; this prepares a value used by the next analysis step. |
| 63 | `        assert customers.buyer.is_unique` | Checks customers.buyer.is_unique to catch an unexpected data or pipeline condition early. |
| 64 | `        assert customers.frequency.sum() == 96203, "Expected the original Olist archive"` | Checks customers.frequency.sum() == 96203, "Expected the original Olist archive" to catch an unexpected data or pipeline condition early. |
| 65 | `        profile = segment(customers)` | Assigns the expression segment(customers) to profile; this prepares a value used by the next analysis step. |
| 66 | `        assert profile.buyers.sum() == len(customers)` | Checks profile.buyers.sum() == len(customers) to catch an unexpected data or pipeline condition early. |
| 67 | `        assert round(profile.sales.sum(), 2) == 13179777.95` | Checks round(profile.sales.sum(), 2) == 13179777.95 to catch an unexpected data or pipeline condition early. |
| 68 | `        profile.to_csv(root / "segments.csv", float_format="%.4f")` | Exports the profile results to CSV so they can be reviewed independently of the code. |
| 69 | `        print(profile.round(3).to_string())` | Prints a check or result so I can inspect what the run produced. |
| 70 | `        print("Customers:", len(customers), "Repeat buyers:", customers.repeat.sum())` | Prints a check or result so I can inspect what the run produced. |
| 71 | `        followup = pd.read_sql_query((root / "followup.sql").read_text(), db)` | Assigns the expression pd.read_sql_query((root / "followup.sql").read_text(), db) to followup; this prepares a value used by the next analysis step. |
| 72 | `        assert len(followup) == 17 and (followup.returned &lt;= followup.buyers).all()` | Checks len(followup) == 17 and (followup.returned <= followup.buyers).all() to catch an unexpected data or pipeline condition early. |
| 73 | `        followup.to_csv(root / "followup.csv", index=False)` | Exports the followup results to CSV so they can be reviewed independently of the code. |
| 74 | `        print("90-day follow-up:", followup.buyers.sum(), followup.returned.sum())` | Prints a check or result so I can inspect what the run produced. |
| 75 | ` ` | Blank line separating logical steps for readability. |


## Supporting Python and SQL files

## [rfm.sql](rfm.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Add up the items before counting purchases.` | This SQL comment explains the purpose of the next query section. |
| 2 | `WITH baskets AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 3 | `    SELECT order_id, SUM(cents) AS amount` | Selects the fields and calculated measures required by the report. |
| 4 | `    FROM order_items` | Sets the source table for this query step. |
| 5 | `    GROUP BY order_id` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 6 | `), purchases AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 7 | `    SELECT customer_unique_id AS buyer,` | A stable buyer key is necessary to recognize purchases made by the same person on different orders. |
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

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Give each observed buyer 90 days after the first recorded purchase.` | This SQL comment explains the purpose of the next query section. |
| 2 | `WITH purchases AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 3 | `  SELECT customer_unique_id AS buyer, DATE(order_purchase_timestamp) AS day` | A stable buyer key is necessary to recognize purchases made by the same person on different orders. |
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



## Notes on interpretation

The code explanations describe the implementation, not proof of model generalization or business impact. Results should be interpreted using the documented data sources, validation approach, and limitations in [README](README.md).
