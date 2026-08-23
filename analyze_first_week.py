import csv
from collections import defaultdict
import datetime

# Aggregate sales and revenue by date
daily_sales = defaultdict(float)
daily_revenue = defaultdict(float)

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        date_str = row['Date'] # Format: YYYY-MM-DD
        units = float(row['Units Sold'])
        price = float(row['Price'])
        revenue = units * price
        
        daily_sales[date_str] += units
        daily_revenue[date_str] += revenue

first_week_sales = []
first_week_revenue = []
other_days_sales = []
other_days_revenue = []

for date_str, units in daily_sales.items():
    date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d')
    revenue = daily_revenue[date_str]
    
    if date_obj.day <= 7:
        first_week_sales.append(units)
        first_week_revenue.append(revenue)
    else:
        other_days_sales.append(units)
        other_days_revenue.append(revenue)

def avg(lst):
    return sum(lst) / len(lst) if lst else 0

avg_first_week_sales = avg(first_week_sales)
avg_other_days_sales = avg(other_days_sales)
overall_avg_sales = avg(list(daily_sales.values()))

avg_first_week_revenue = avg(first_week_revenue)
avg_other_days_revenue = avg(other_days_revenue)
overall_avg_revenue = avg(list(daily_revenue.values()))

print("--- Analysis: First Week (Days 1-7) vs. Rest of Month ---")
print(f"First Week Avg Daily Units Sold: {avg_first_week_sales:.1f}")
print(f"Rest of Month Avg Daily Units Sold: {avg_other_days_sales:.1f}")
print(f"Overall Avg Daily Units Sold: {overall_avg_sales:.1f}")
print(f"Difference (First Week vs Overall): {avg_first_week_sales - overall_avg_sales:.1f} units")
print()
print(f"First Week Avg Daily Revenue: ${avg_first_week_revenue:.2f}")
print(f"Rest of Month Avg Daily Revenue: ${avg_other_days_revenue:.2f}")
print(f"Overall Avg Daily Revenue: ${overall_avg_revenue:.2f}")
print(f"Difference (First Week vs Overall): ${avg_first_week_revenue - overall_avg_revenue:.2f}")
