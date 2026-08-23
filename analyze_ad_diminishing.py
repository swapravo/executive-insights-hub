import csv
from collections import defaultdict
import statistics

# Store ad spend and units
data_by_product = defaultdict(list)

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = row['Product']
        ad = float(row['Ad Spend'])
        units = float(row['Units Sold'])
        data_by_product[p].append({'ad': ad, 'units': units})

def avg(lst): return sum(lst)/len(lst) if lst else 0

for p, data in data_by_product.items():
    # Sort by ad spend
    data.sort(key=lambda x: x['ad'])
    
    # Split into quartiles (4 tiers of ad spend)
    n = len(data)
    q1 = data[:n//4]
    q2 = data[n//4:n//2]
    q3 = data[n//2:3*n//4]
    q4 = data[3*n//4:]
    
    print(f"--- {p} ---")
    
    def print_tier(name, tier):
        ad_avg = avg([d['ad'] for d in tier])
        units_avg = avg([d['units'] for d in tier])
        return ad_avg, units_avg
        
    ad1, u1 = print_tier("Tier 1 (Lowest 25%)", q1)
    ad2, u2 = print_tier("Tier 2", q2)
    ad3, u3 = print_tier("Tier 3", q3)
    ad4, u4 = print_tier("Tier 4 (Highest 25%)", q4)
    
    print(f"Tier 1 (Lowest 25% Ad Spend): Avg Ad=${ad1:.0f} -> Avg Sales={u1:.1f} units")
    print(f"Tier 2 (Lower Mid 25%):       Avg Ad=${ad2:.0f} -> Avg Sales={u2:.1f} units")
    print(f"Tier 3 (Upper Mid 25%):       Avg Ad=${ad3:.0f} -> Avg Sales={u3:.1f} units")
    print(f"Tier 4 (Highest 25% Ad Spend):Avg Ad=${ad4:.0f} -> Avg Sales={u4:.1f} units")
    
    # Calculate ROI or ratio
    print(f"Growth from Tier 1 to Tier 4:")
    print(f"  Ad Spend increased by: {ad4/ad1:.1f}x")
    print(f"  Sales increased by:    {u4/u1:.1f}x")
    print()

