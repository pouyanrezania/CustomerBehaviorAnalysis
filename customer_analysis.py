
import pandas as pd
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

data = pd.read_csv("data/online_retail.csv")
data = data.dropna()
data = data[data['Quantity'] > 0]
data = data[data['UnitPrice'] > 0]
data['TotalAmount'] = data['Quantity'] * data['UnitPrice']

X = data[['Quantity', 'UnitPrice', 'TotalAmount']]

inertia = []
for k in range(1, 6):
    kmeans = KMeans(n_clusters=k, random_state=42)
    kmeans.fit(X)
    inertia.append(kmeans.inertia_)

plt.plot(range(1,6), inertia, marker='o')
plt.xlabel('Number of clusters')
plt.ylabel('Inertia')
plt.show()

kmeans = KMeans(n_clusters=3, random_state=42)
data['Cluster'] = kmeans.fit_predict(X)

plt.scatter(data['Quantity'], data['UnitPrice'], c=data['Cluster'])
plt.xlabel('Quantity')
plt.ylabel('UnitPrice')
plt.show()
