import csv
from collections import defaultdict
import statistics

products = defaultdict(lambda: {
    'total_sales': [],
    'promo_sales': [],
    'no_promo_sales': [],
    'holiday_sales': [],
    'no_holiday_sales': [],
    'weekend_sales': [],
    'weekday_sales': [],
    'high_ad_sales': [],
    'low_ad_sales': []
})

ad_spends = defaultdict(list)

# Read first to find median ad spend per product for high/low threshold
with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        ad_spends[row['Product']].append(float(row['Ad Spend']))

median_ad_spend = {p: statistics.median(spends) for p, spends in ad_spends.items()}

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = row['Product']
        u = float(row['Units Sold'])
        promo = row['Promotion'] == 'Yes'
        holiday = row['Holiday'] == 'Yes'
        weekend = row['Day of Week'] in ['Saturday', 'Sunday']
        high_ad = float(row['Ad Spend']) > median_ad_spend[p]
        
        products[p]['total_sales'].append(u)
        
        if promo: products[p]['promo_sales'].append(u)
        else: products[p]['no_promo_sales'].append(u)
        
        if holiday: products[p]['holiday_sales'].append(u)
        else: products[p]['no_holiday_sales'].append(u)
        
        if weekend: products[p]['weekend_sales'].append(u)
        else: products[p]['weekday_sales'].append(u)
        
        if high_ad: products[p]['high_ad_sales'].append(u)
        else: products[p]['low_ad_sales'].append(u)

def avg(lst):
    return sum(lst)/len(lst) if lst else 0

for p, data in products.items():
    print(f"--- {p} ---")
    print(f"Overall Avg: {avg(data['total_sales']):.1f}")
    
    p_avg = avg(data['promo_sales'])
    np_avg = avg(data['no_promo_sales'])
    print(f"Promotion: Yes={p_avg:.1f}, No={np_avg:.1f} (+{p_avg - np_avg:.1f} diff)")
    
    h_avg = avg(data['holiday_sales'])
    nh_avg = avg(data['no_holiday_sales'])
    print(f"Holiday: Yes={h_avg:.1f}, No={nh_avg:.1f} (+{h_avg - nh_avg:.1f} diff)")
    
    we_avg = avg(data['weekend_sales'])
    wd_avg = avg(data['weekday_sales'])
    print(f"Weekend: Yes={we_avg:.1f}, No={wd_avg:.1f} (+{we_avg - wd_avg:.1f} diff)")
    
    ha_avg = avg(data['high_ad_sales'])
    la_avg = avg(data['low_ad_sales'])
    print(f"High Ad Spend: Yes={ha_avg:.1f}, No={la_avg:.1f} (+{ha_avg - la_avg:.1f} diff)")
    print()

