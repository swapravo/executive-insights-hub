import csv
from collections import defaultdict
import datetime

# Aggregate sales and revenue by date
daily_sales = defaultdict(float)
daily_revenue = defaultdict(float)

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        date_str = row['Date']
        units = float(row['Units Sold'])
        price = float(row['Price'])
        revenue = units * price
        
        daily_sales[date_str] += units
        daily_revenue[date_str] += revenue

week_sales = defaultdict(list)
week_revenue = defaultdict(list)

for date_str, units in daily_sales.items():
    date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d')
    revenue = daily_revenue[date_str]
    
    day = date_obj.day
    if day <= 7:
        week = "Week 1 (Days 1-7)"
    elif day <= 14:
        week = "Week 2 (Days 8-14)"
    elif day <= 21:
        week = "Week 3 (Days 15-21)"
    elif day <= 28:
        week = "Week 4 (Days 22-28)"
    else:
        week = "Week 5 (Days 29+)"
        
    week_sales[week].append(units)
    week_revenue[week].append(revenue)

def avg(lst):
    return sum(lst) / len(lst) if lst else 0

print("--- Week-wise Average Daily Sales ---")
for week in sorted(week_sales.keys()):
    avg_u = avg(week_sales[week])
    avg_r = avg(week_revenue[week])
    print(f"{week}:")
    print(f"  Avg Daily Units: {avg_u:.1f}")
    print(f"  Avg Daily Revenue: ${avg_r:.2f}")
    print()

