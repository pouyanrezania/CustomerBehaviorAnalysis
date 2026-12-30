"""Build customer-level RFM segments from an Olist Kaggle zip."""

import sqlite3
import sys
import zipfile
from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import numpy as np

root = Path(__file__).resolve().parent
tables = {
    "orders": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
    ],
    "customers": ["customer_id", "customer_unique_id"],
    "order_items": ["order_id", "price"],
}


def read_tables(db, archive):
    with zipfile.ZipFile(archive) as z:
        for table, columns in tables.items():
            with z.open("olist_" + table + "_dataset.csv") as f:
                df = pd.read_csv(f, usecols=columns)
            if table == "order_items":
                # Work in cents so the totals stay exact.
                df["cents"] = (100 * df.price).round().astype(int)
            df.to_sql(table, db, index=False)


def segment(customers):
    features = ["recency", "frequency", "spend"]
    # Reduce the influence of very large baskets before scaling.
    logged = np.log1p(customers[features])
    x = StandardScaler().fit_transform(logged)
    model = KMeans(n_clusters=4, random_state=42, n_init=10)
    customers["cluster"] = model.fit_predict(x)
    customers["repeat"] = customers.frequency > 1
    profile = customers.groupby("cluster").agg(
        buyers=("frequency", "size"),
        orders=("frequency", "sum"),
        median_days=("recency", "median"),
        median_spend=("spend", "median"),
        repeat_share=("repeat", "mean"),
        sales=("spend", "sum"),
    )
    return profile.sort_values("median_days")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Run python3 customer_analysis.py path/to/olist.zip")
    with sqlite3.connect(":memory:") as db:
        read_tables(db, sys.argv[1])
        customers = pd.read_sql_query((root / "rfm.sql").read_text(), db)
        assert customers.buyer.is_unique
        assert customers.frequency.sum() == 96203, "Expected the original Olist archive"
        profile = segment(customers)
        assert profile.buyers.sum() == len(customers)
        assert round(profile.sales.sum(), 2) == 13179777.95
        profile.to_csv(root / "segments.csv", float_format="%.4f")
        print(profile.round(3).to_string())
        print("Customers:", len(customers), "Repeat buyers:", customers.repeat.sum())
        followup = pd.read_sql_query((root / "followup.sql").read_text(), db)
        assert len(followup) == 17 and (followup.returned <= followup.buyers).all()
        followup.to_csv(root / "followup.csv", index=False)
        print("90-day follow-up:", followup.buyers.sum(), followup.returned.sum())
