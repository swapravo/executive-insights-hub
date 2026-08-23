import csv
from collections import defaultdict
import json
import datetime

daily_sales = defaultdict(lambda: defaultdict(float))
dates_set = set()

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        date_str = row['Date']
        dates_set.add(date_str)
        p = row['Product']
        units = float(row['Units Sold'])
        daily_sales[p][date_str] += units

sorted_dates = sorted(list(dates_set))
print(f"Date range: {sorted_dates[0]} to {sorted_dates[-1]}")

monthly_totals = defaultdict(lambda: defaultdict(float))
monthly_counts = defaultdict(lambda: defaultdict(int))
months = set()

for p, dates_data in daily_sales.items():
    for date_str, units in dates_data.items():
        dt = datetime.datetime.strptime(date_str, '%Y-%m-%d')
        month_str = dt.strftime('%Y-%m')  # e.g., '2025-01'
        months.add(month_str)
        monthly_totals[p][month_str] += units
        monthly_counts[p][month_str] += 1

sorted_months = sorted(list(months))

products = list(daily_sales.keys())
datasets = []
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']

for i, p in enumerate(products):
    data = []
    for m in sorted_months:
        avg_daily = monthly_totals[p][m] / monthly_counts[p][m] if monthly_counts[p][m] > 0 else 0
        data.append(avg_daily)
        
    datasets.append({
        'label': p,
        'data': data,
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
    <title>Yearly Demand Growth</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; background:#f8f9fa; color:#333; }}
        h2 {{ text-align: center; color: #2c3e50; }}
        .chart-container {{ background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 80%; margin: 0 auto; }}
        p.desc {{ text-align: center; color: #7f8c8d; }}
    </style>
</head>
<body>
    <h2>Demand Growth Over Time (Month-by-Month)</h2>
    <p class="desc">Average Daily Units Sold for each product across the entire year.</p>
    
    <div class="chart-container">
        <canvas id="growthChart"></canvas>
    </div>

    <script>
        new Chart(document.getElementById('growthChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(sorted_months)},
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

with open('yearly_demand_growth.html', 'w') as f:
    f.write(html_content)

print("HTML plot generated as yearly_demand_growth.html")
