import csv
from collections import defaultdict

totals = defaultdict(lambda: {
    'gross_units': 0,
    'returns': 0,
    'gross_revenue': 0,
    'net_revenue': 0,
    'total_cogs': 0,
    'ad_spend': 0,
    'cancellation_cost': 0
})

with open('freshbite_foods_demand_forecasting_2023_2026_H1_updated.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = row['Product']
        units = float(row['Units Sold'])
        returns = float(row['Returns & Cancellations'])
        price = float(row['Price'])
        unit_cost = float(row['Unit Cost'])
        ad_spend = float(row['Ad Spend'])
        canc_cost = float(row['Returns & Cancellation Cost'])
        
        gross_rev = units * price
        net_rev = (units - returns) * price
        cogs = units * unit_cost
        
        t = totals[p]
        t['gross_units'] += units
        t['returns'] += returns
        t['gross_revenue'] += gross_rev
        t['net_revenue'] += net_rev
        t['total_cogs'] += cogs
        t['ad_spend'] += ad_spend
        t['cancellation_cost'] += canc_cost

print("=== Product Profitability (Total 3.5 Years) ===")
print(f"{'Product':<25} | {'Net Revenue':>15} | {'COGS':>15} | {'Ad Spend':>15} | {'Cancel Costs':>15} | {'GROSS PROFIT':>15} | {'Margin %':>10}")
print("-" * 120)

for p, t in totals.items():
    profit = t['net_revenue'] - t['total_cogs'] - t['ad_spend'] - t['cancellation_cost']
    margin = (profit / t['net_revenue'] * 100) if t['net_revenue'] else 0
    print(f"{p:<25} | ₹{t['net_revenue']:>14,.0f} | ₹{t['total_cogs']:>14,.0f} | ₹{t['ad_spend']:>14,.0f} | ₹{t['cancellation_cost']:>14,.0f} | ₹{profit:>14,.0f} | {margin:>9.1f}%")

