import csv
from collections import defaultdict
import json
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

products = list(daily_sales.keys())
weeks = ["Week 1", "Week 2", "Week 3", "Week 4"]
product_weekly_data = {}

for p, dates_data in daily_sales.items():
    week_totals = defaultdict(float)
    week_counts = defaultdict(int)
    
    for date_str, units in dates_data.items():
        day = datetime.datetime.strptime(date_str, '%Y-%m-%d').day
        week = get_week(day)
        week_totals[week] += units
        week_counts[week] += 1
        
    product_weekly_data[p] = [
        week_totals["Week 1"] / week_counts["Week 1"],
        week_totals["Week 2"] / week_counts["Week 2"],
        week_totals["Week 3"] / week_counts["Week 3"],
        week_totals["Week 4"] / week_counts["Week 4"]
    ]

colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']
datasets = []

for i, p in enumerate(products):
    datasets.append({
        'label': p,
        'data': product_weekly_data[p],
        'borderColor': colors[i % len(colors)],
        'backgroundColor': colors[i % len(colors)],
        'borderWidth': 3,
        'fill': False,
        'tension': 0.1,
        'pointRadius': 5,
        'pointHoverRadius': 7
    })

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Weekly Demand Growth</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; background:#f8f9fa; color:#333; }}
        h2 {{ text-align: center; color: #2c3e50; }}
        .chart-container {{ background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 80%; margin: 0 auto; }}
        p.desc {{ text-align: center; color: #7f8c8d; }}
    </style>
</head>
<body>
    <h2>Demand Growth Over Time (Week-by-Week)</h2>
    <p class="desc">Average Daily Units Sold for each product as the month progresses.</p>
    
    <div class="chart-container">
        <canvas id="growthChart"></canvas>
    </div>

    <script>
        new Chart(document.getElementById('growthChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(weeks)},
                datasets: {json.dumps(datasets)}
            }},
            options: {{
                responsive: true,
                interaction: {{ mode: 'index', intersect: false }},
                scales: {{
                    y: {{ 
                        beginAtZero: false, 
                        title: {{ display: true, text: 'Average Daily Units Sold' }} 
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""

with open('weekly_demand_growth.html', 'w') as f:
    f.write(html_content)

print("HTML plot generated as weekly_demand_growth.html")
