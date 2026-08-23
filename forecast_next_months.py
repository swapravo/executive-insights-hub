import csv
from collections import defaultdict
import datetime

monthly_by_product = defaultdict(lambda: defaultdict(list))

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        dt = datetime.datetime.strptime(row['Date'], '%Y-%m-%d')
        p = row['Product']
        units = float(row['Units Sold'])
        monthly_by_product[p][dt.month].append(units)

def avg(lst): return sum(lst)/len(lst) if lst else 0

products = list(monthly_by_product.keys())

print("=== Simple Trend Forecast for Jan, Feb, Mar 2026 ===")
for p in products:
    # Get monthly averages for 2025
    y = [avg(monthly_by_product[p].get(m, [])) for m in range(1, 13)]
    
    # We will use the last 3 months (Oct, Nov, Dec) to get the current momentum
    # and apply a conservative growth/decay rate. 
    # Or, we can do a simple linear regression on all 12 months.
    # Let's do linear regression using basic math.
    n = 12
    x = list(range(1, 13))
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi**2 for xi in x)
    
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x**2)
    intercept = (sum_y - slope * sum_x) / n
    
    # Forecast for months 13 (Jan), 14 (Feb), 15 (Mar)
    jan_forecast = slope * 13 + intercept
    feb_forecast = slope * 14 + intercept
    mar_forecast = slope * 15 + intercept
    
    # Calculate Total Monthly Units (assuming 31 days in Jan, 28 in Feb, 31 in Mar)
    # The averages are daily sales.
    print(f"\n{p}:")
    print(f"  Jan 2026 (Avg Daily): {jan_forecast:.1f} -> Est. Total Month: {jan_forecast * 31:,.0f} units")
    print(f"  Feb 2026 (Avg Daily): {feb_forecast:.1f} -> Est. Total Month: {feb_forecast * 28:,.0f} units")
    print(f"  Mar 2026 (Avg Daily): {mar_forecast:.1f} -> Est. Total Month: {mar_forecast * 31:,.0f} units")

