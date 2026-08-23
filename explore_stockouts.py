import pandas as pd
import numpy as np

file_path = '/Users/swapravo/Documents/projects/demand_forcasting/freshbite_foods_demand_forecasting_2023_2026_H1.csv'
df = pd.read_csv(file_path)

print(df.head())
print("Total rows:", len(df))

# Check the distribution of Units Sold vs Opening Inventory
# How often is Units Sold > Opening Inventory?
count_potential_stockouts = len(df[df['Units Sold'] > df['Opening Inventory']])
print(f"Rows where Units Sold > Opening Inventory: {count_potential_stockouts}")

# How often does Units Received > 0?
print(f"Rows where Units Received > 0: {len(df[df['Units Received'] > 0])}")

# Let's find "peak demands". Say > 90th percentile of Units Sold per product
df['90th_perc'] = df.groupby('Product')['Units Sold'].transform(lambda x: x.quantile(0.9))
peak_demands = df[df['Units Sold'] > df['90th_perc']]
print(f"Rows with Peak Demand (>90th percentile): {len(peak_demands)}")
