# Customer Retention | Who came back within 90 days?

## How I would explain it in an interview

I started with what sounded like a simple count. How many customers ordered again? I almost used the order-level customer ID. That would have treated the same person as a new buyer each time. In [rfm.sql](rfm.sql) I switched to the stable ID, added the items within each order and counted purchases. I checked that I still had 96,203 orders.

I found 2,789 repeat buyers. Then I realized a January buyer had much longer to come back than someone who first appeared in August. I wrote [a second query](followup.sql) to give everyone the same 90 days. I took the first purchase date I could see, kept full monthly cohorts through May 2018 and looked for a purchase on days 1 through 90. Two orders on the same day count as one visit here.

Of 75,130 eligible buyers, 976 came back within 90 days, about 1.30%. For example, [May 2018](followup.csv) had 88 returns among 6,508 buyers. The earlier 3% figure answers a different question. I wouldn't describe the difference as falling retention.

I also tried grouping customers by recency, frequency and spending. That helped describe one-time buyers, but I would use the simpler 90-day measure to evaluate a follow-up offer. I'd randomly hold out a comparison group and check both return rate and margin. The first purchase here is only the first one I can see in the file.

## A closer look at the code

- `df["cents"]`: Store money as integer cents before summing orders. this avoids small floating-point discrepancies.
- `np.log1p(`: Compresses very large spending and frequency values before scaling so extreme buyers dominate less.
- `StandardScaler().fit_transform`: Puts recency, frequency and spend on comparable scales before distance-based clustering.
- `KMeans(n_clusters=4`: Four clusters are an exploratory segmentation choice, not evidence that four is an optimal business grouping.
- `customer_unique_id AS buyer`: A stable buyer key is necessary to recognize purchases made by the same person on different orders.
- `first_day<='2018-05-31'`: Excludes buyers without a complete 90-day follow-up before the data cutoff.

[Full line-by-line reference for the earlier version](https://github.com/pouyanrezania/CustomerBehaviorAnalysis/blob/188ec94547232ac30911a783c9fa99e15dbbd128/step%20by%20step.md) · [Back to the project](README.md)
