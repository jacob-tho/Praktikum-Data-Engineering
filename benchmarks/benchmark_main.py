import time
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from main import getRecentTracks, Warehouse
import Extraction.lastfm as lastfm
import asyncio
from Transforms.clean import clean, get_meta

# Sample-Rates of Rows
sample_rates = [0.02, 0.04, 0.08, 0.16]

artist_name = "System of a Down"
warehouse = Warehouse()

print("Fetching full data set...")
targets = lastfm.get_targets(artist_name)
df_full = clean(asyncio.run(lastfm.fetch_all_users(targets)))
n_total = len(df_full)
print(f"Total rows: {n_total}")

durations = []
row_counts = []

for rate in sample_rates:
    print(f"\nRunning sample benchmark for {int(rate * 100)}%...")

    df_sample = df_full.sample(frac=rate, random_state=42)
    print(len(df_sample))
    row_counts.append(len(df_sample))

    start = time.time()

    rdf, _ = get_meta(df_sample, warehouse)

    f = rdf.groupby([rdf.date.dt.date,'artist','name']).agg(
        nListener=('user','nunique'),
        nListen=('user','count')
    ).reset_index()
    f = f[['name','date','nListen','nListener']]

    for _, r in f.iterrows():
        warehouse.updateFacts(*r)

    duration = time.time() - start
    durations.append(duration)


# Line-Plot: Time vs. Row Count
plt.figure(figsize=(10, 5))
plt.plot(row_counts, durations, 'o-', label="Measured time", color="tab:blue")

# Curve-Fitting for estimating O-Notation
z = np.polyfit(row_counts, durations, 2)
p = np.poly1d(z)
x_vals = np.linspace(0, max(row_counts), 100)
plt.plot(x_vals, p(x_vals), '--', label="Quadratic Fit (O(n²))", color="tab:red")

z_linear = np.polyfit(row_counts, durations, 1)
p_linear = np.poly1d(z_linear)
plt.plot(x_vals, p_linear(x_vals), ':', label="Linear Fit (O(n))", color="tab:green")

plt.title("Benchmark: Time vs. Row Count")
plt.xlabel("Rows sampled")
plt.ylabel("Time in Seconds")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("benchmark_main.png")
plt.show()
