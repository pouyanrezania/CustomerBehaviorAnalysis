# Customer Retention | Who came back within 90 days?

[My interview walkthrough](step%20by%20step.md) · [Portfolio](https://github.com/pouyanrezania)

Across 75,130 buyers with a full follow-up window, 976 bought again on a later day within 90 days. [See the cohort results](followup.csv).

How many people actually came back for a second purchase? In 96,203 delivered orders I found 93,096 distinct buyers. Only 2,789 bought more than once during the period, about 3%.

![About 3 in 100 buyers returned](results.svg)

## What changed when I grouped by customer

An expensive purchase doesn't necessarily mean a loyal customer. I needed purchase history for each person, so I grouped orders using Olist's customer_unique_id. The ordinary customer_id can change between purchases.

1. [My Python script](customer_analysis.py) reads three CSV files straight from a zip and loads the fields I need into SQLite. I kept prices in cents and checked both order volume and the merchandise total.
2. [My SQL query](rfm.sql) sums items before counting orders. I calculated days since the last purchase, order count and total spend for each buyer. These are the three parts of RFM.
3. I applied log1p and standardized the features before K-means so a handful of big purchases would have less influence. I tried four groups as an exploratory choice.
4. I compared each group's median spend and repeat share. In this run all repeat buyers fell into one group, with 5,896 orders. A simple repeat flag would answer my first question. Clustering also helped me see differences among one-time buyers.

[View the four groups](segments.csv). Cluster numbers are labels only. I would test a second-purchase offer with a control group before assuming it improves retention. Newer customers also had less time to come back.

## Run with the original data

Download the original ZIP from the source below. Keep the CSVs zipped.

~~~bash
python3 -m pip install -r requirements.txt
python3 customer_analysis.py /path/to/olist.zip
~~~

I used delivered purchases from January 2017 through August 2018 with a recorded delivery date. Recency is measured on September 1, 2018. I saved only group totals.

## Source

I adapted the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) by filtering and aggregating the original tables. This educational project and its derived data are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
