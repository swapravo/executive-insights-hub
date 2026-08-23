import csv
from collections import defaultdict
import datetime
import statistics

monthly_by_product = defaultdict(lambda: defaultdict(list))
monthly_total = defaultdict(list)

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        dt = datetime.datetime.strptime(row['Date'], '%Y-%m-%d')
        p = row['Product']
        units = float(row['Units Sold'])
        monthly_by_product[p][dt.month].append(units)
        monthly_total[dt.month].append(units)

def avg(lst): return round(sum(lst)/len(lst), 1) if lst else 0

products = list(monthly_by_product.keys())
month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
               7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}

# Check if all products grow proportionally (brand) or diverge (seasonal/product-specific)
print("=== Monthly Average Daily Sales Per Product ===")
for m in range(1, 13):
    vals = [avg(monthly_by_product[p].get(m, [])) for p in products]
    total = avg(monthly_total[m])
    print(f"{month_names[m]}: {' | '.join([f'{p[:10]}={v}' for p,v in zip(products, vals)])} | ALL={total}")

print()

# Compute month-over-month growth rate for each product
print("=== Month-over-Month Growth Rates ===")
for p in products:
    print(f"\n{p}:")
    prev = None
    for m in range(1, 13):
        curr = avg(monthly_by_product[p].get(m, []))
        if prev:
            growth = ((curr - prev) / prev) * 100
            print(f"  {month_names[m-1]} -> {month_names[m]}: {prev} -> {curr} ({growth:+.1f}%)")
        prev = curr

print()

# Check correlation between products month-by-month (if they rise/fall together, it's brand-wide)
print("=== Correlation check: do all products move together? ===")
for m in range(1, 13):
    vals = [avg(monthly_by_product[p].get(m, [])) for p in products]
    # Normalize to index (Jan=100)
    pass

# Show Jan vs Dec comparison
print("\n=== January vs December (start vs end of year) ===")
for p in products:
    jan = avg(monthly_by_product[p].get(1, []))
    dec = avg(monthly_by_product[p].get(12, []))
    growth = ((dec - jan) / jan) * 100 if jan else 0
    print(f"{p}: Jan={jan} -> Dec={dec} ({growth:+.1f}% annual growth)")

# Check if "winter" months (Oct-Feb) are higher than summer months (Apr-Sep)
print("\n=== Winter vs Summer (India) ===")
winter_months = [10, 11, 12, 1, 2]
summer_months = [4, 5, 6, 7, 8, 9]
for p in products:
    winter_vals = [v for m in winter_months for v in monthly_by_product[p].get(m, [])]
    summer_vals = [v for m in summer_months for v in monthly_by_product[p].get(m, [])]
    w_avg = avg(winter_vals)
    s_avg = avg(summer_vals)
    diff = ((w_avg - s_avg) / s_avg) * 100 if s_avg else 0
    print(f"{p}: Winter avg={w_avg} | Summer avg={s_avg} | Diff={diff:+.1f}%")

