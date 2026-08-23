import csv
from collections import defaultdict
import json
import statistics
import datetime

# Data structures
promo_data = defaultdict(lambda: {'yes': [], 'no': []})
weekend_data = defaultdict(lambda: {'weekend': [], 'weekday': []})
daily_sales_total = defaultdict(float) # for week-wise

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = row['Product']
        units = float(row['Units Sold'])
        promo = row['Promotion'] == 'Yes'
        weekend = row['Day of Week'] in ['Saturday', 'Sunday']
        date_str = row['Date']
        
        # Promo
        if promo: promo_data[p]['yes'].append(units)
        else: promo_data[p]['no'].append(units)
            
        # Weekend
        if weekend: weekend_data[p]['weekend'].append(units)
        else: weekend_data[p]['weekday'].append(units)
            
        # For week-wise, aggregate total units per day across all products
        daily_sales_total[date_str] += units

def avg(lst): return sum(lst)/len(lst) if lst else 0

products = list(promo_data.keys())

# Averages for Promo
promo_yes_avg = [avg(promo_data[p]['yes']) for p in products]
promo_no_avg = [avg(promo_data[p]['no']) for p in products]

# Averages for Weekend
weekend_avg = [avg(weekend_data[p]['weekend']) for p in products]
weekday_avg = [avg(weekend_data[p]['weekday']) for p in products]

# Week-wise calculations
week_sales = defaultdict(list)
for date_str, units in daily_sales_total.items():
    day = datetime.datetime.strptime(date_str, '%Y-%m-%d').day
    if day <= 7: week = "Week 1"
    elif day <= 14: week = "Week 2"
    elif day <= 21: week = "Week 3"
    elif day <= 28: week = "Week 4"
    else: week = "Week 5"
    week_sales[week].append(units)

weeks = ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5"]
week_averages = [avg(week_sales[w]) for w in weeks]


html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Impact of Other Factors on Sales</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; background:#f8f9fa; color:#333; }}
        h1 {{ text-align: center; margin-bottom: 40px; }}
        .container {{ display: flex; flex-direction: column; align-items: center; gap: 40px; }}
        .chart-box {{ background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 80%; }}
        h3 {{ text-align: center; color: #2c3e50; }}
        p.description {{ text-align: center; font-size: 0.9em; color: #7f8c8d; margin-bottom: 20px; }}
    </style>
</head>
<body>
    <h1>Impact of Promotions, Weekends, and Timing on Sales</h1>

    <div class="container">
        <!-- Promo Chart -->
        <div class="chart-box">
            <h3>1. The Promotion Effect</h3>
            <p class="description">Comparing average daily sales with vs. without active promotions.</p>
            <canvas id="promoChart"></canvas>
        </div>

        <!-- Weekend Chart -->
        <div class="chart-box">
            <h3>2. The Weekend Effect</h3>
            <p class="description">Comparing average daily sales on Weekends (Sat/Sun) vs. Weekdays (Mon-Fri).</p>
            <canvas id="weekendChart"></canvas>
        </div>
        
        <!-- Week-wise Chart -->
        <div class="chart-box">
            <h3>3. The Week-wise Effect (Momentum)</h3>
            <p class="description">Average total daily units sold across the whole catalog, broken down by week of the month.</p>
            <canvas id="weekChart"></canvas>
        </div>
    </div>

    <script>
        // Promo Chart
        new Chart(document.getElementById('promoChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(products)},
                datasets: [
                    {{
                        label: 'With Promotion',
                        data: {json.dumps(promo_yes_avg)},
                        backgroundColor: '#e74c3c'
                    }},
                    {{
                        label: 'No Promotion',
                        data: {json.dumps(promo_no_avg)},
                        backgroundColor: '#bdc3c7'
                    }}
                ]
            }},
            options: {{ responsive: true }}
        }});

        // Weekend Chart
        new Chart(document.getElementById('weekendChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(products)},
                datasets: [
                    {{
                        label: 'Weekend',
                        data: {json.dumps(weekend_avg)},
                        backgroundColor: '#3498db'
                    }},
                    {{
                        label: 'Weekday',
                        data: {json.dumps(weekday_avg)},
                        backgroundColor: '#bdc3c7'
                    }}
                ]
            }},
            options: {{ responsive: true }}
        }});
        
        // Week Chart
        new Chart(document.getElementById('weekChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(weeks)},
                datasets: [
                    {{
                        label: 'Total Daily Units Sold',
                        data: {json.dumps(week_averages)},
                        backgroundColor: '#9b59b6'
                    }}
                ]
            }},
            options: {{ 
                responsive: true,
                scales: {{ y: {{ beginAtZero: false, min: 1500 }} }}
            }}
        }});
    </script>
</body>
</html>
"""

with open('other_factors_impact.html', 'w') as f:
    f.write(html_content)

print("HTML plot generated as other_factors_impact.html")
