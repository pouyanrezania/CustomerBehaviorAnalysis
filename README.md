# Customer Retention | Who came back within 90 days?

**[Interview walkthrough + line-by-line explanation of the main Python script](INTERVIEW_CODE_WALKTHROUGH.md)** · **[Supporting Python and SQL code explained](ADDITIONAL_CODE_WALKTHROUGH.md)**

Across 75,130 buyers with a full follow-up window, 976 bought again on a later day within 90 days. [See the cohort results](followup.csv).

How many people actually came back for a second purchase? In 96,203 delivered orders I found 93,096 distinct buyers. Only 2,789 bought more than once during the period, about 3%.

[How I would explain this in an interview](#my-walkthrough)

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

[More projects by Pouyan Rezania](https://github.com/pouyanrezania)

## My walkthrough

I started with what sounded like a simple count. How many customers ordered again? I almost used the order-level customer ID. That would have treated the same person as a new buyer each time. In [rfm.sql](rfm.sql) I switched to the stable ID, added the items within each order and counted purchases. I checked that I still had 96,203 orders.

I found 2,789 repeat buyers. Then I realized a January buyer had much longer to come back than someone who first appeared in August. I wrote [a second query](followup.sql) to give everyone the same 90 days. I took the first purchase date I could see, kept full monthly cohorts through May 2018 and looked for a purchase on days 1 through 90. Two orders on the same day count as one visit here.

Of 75,130 eligible buyers, 976 came back within 90 days, about 1.30%. For example, [May 2018](followup.csv) had 88 returns among 6,508 buyers. The earlier 3% figure answers a different question. I wouldn't describe the difference as falling retention.

I also tried grouping customers by recency, frequency and spending. That helped describe one-time buyers, but I would use the simpler 90-day measure to evaluate a follow-up offer. I'd randomly hold out a comparison group and check both return rate and margin. The first purchase here is only the first one I can see in the file.

## What a retention team could do with this

I would use the 90-day return measure before judging a follow-up campaign. The overall 3% repeat-buyer figure includes people with very different amounts of time to return. Restricting the comparison to 75,130 buyers with a full 90-day window produced a 1.30% return rate. That is not evidence that retention fell; the two measures answer different questions. A marketing team could test an offer with a randomized control group and compare repeat purchases and margin before scaling it.

## How I would explain my approach in an interview

The difficult part was identifying a buyer correctly and giving buyers a fair comparison period. I used the stable customer identifier, checked order counts after combining item rows, and then built a second query for 90-day follow-up. I explored RFM clustering too, but a straightforward repeat-purchase measure was more useful for the original question. I would not claim the clusters predict future behavior without testing them on later data.
