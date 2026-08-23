import csv
from collections import defaultdict
import datetime

# Aggregate daily units sold per product
daily_sales = defaultdict(lambda: defaultdict(float))

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = row['Product']
        date_str = row['Date']
        units = float(row['Units Sold'])
        daily_sales[p][date_str] += units

def get_week(day):
    if day <= 7: return "Week 1"
    elif day <= 14: return "Week 2"
    elif day <= 21: return "Week 3"
    elif day <= 28: return "Week 4"
    else: return "Week 5"

for p, dates_data in daily_sales.items():
    week_totals = defaultdict(float)
    week_counts = defaultdict(int)
    
    for date_str, units in dates_data.items():
        day = datetime.datetime.strptime(date_str, '%Y-%m-%d').day
        week = get_week(day)
        week_totals[week] += units
        week_counts[week] += 1
        
    print(f"--- {p} ---")
    w1_avg = week_totals["Week 1"] / week_counts["Week 1"]
    w2_avg = week_totals["Week 2"] / week_counts["Week 2"]
    w3_avg = week_totals["Week 3"] / week_counts["Week 3"]
    w4_avg = week_totals["Week 4"] / week_counts["Week 4"]
    # skip week 5 for growth comparison as it's partial
    
    print(f"Week 1 Avg Daily: {w1_avg:.1f}")
    print(f"Week 2 Avg Daily: {w2_avg:.1f}")
    print(f"Week 3 Avg Daily: {w3_avg:.1f}")
    print(f"Week 4 Avg Daily: {w4_avg:.1f}")
    
    growth = ((w4_avg - w1_avg) / w1_avg) * 100
    print(f"Growth (Week 1 to Week 4): {growth:.1f}%")
    print()

