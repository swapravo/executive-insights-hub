import csv
from collections import defaultdict
import json
import datetime
import statistics

daily_sales = defaultdict(lambda: defaultdict(float))
dates_set = set()

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        date_str = row['Date']
        p = row['Product']
        units = float(row['Units Sold'])
        daily_sales[p][date_str] += units
        dates_set.add(date_str)

sorted_dates = sorted(list(dates_set))
products = list(daily_sales.keys())
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']

def moving_average(data, window):
    result = []
    for i in range(len(data)):
        if i < window - 1:
            result.append(None)
        else:
            result.append(sum(data[i - window + 1 : i + 1]) / window)
    return result

# ─────────────────────────────────────────────────────────────
# FILE 1: moving_average_demand.html  (7-day + 30-day MA)
# ─────────────────────────────────────────────────────────────
charts_html = ""
scripts = ""

for i, p in enumerate(products):
    raw  = [daily_sales[p].get(d, 0) for d in sorted_dates]
    ma7  = moving_average(raw, 7)
    ma30 = moving_average(raw, 30)
    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)
    chart_id = f"chart_{i}"

    charts_html += f"""
    <div class="chart-box">
        <h3>{p}</h3>
        <canvas id="{chart_id}"></canvas>
    </div>
    """

    scripts += f"""
    (function() {{
        new Chart(document.getElementById('{chart_id}').getContext('2d'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(sorted_dates)},
                datasets: [
                    {{
                        label: 'Daily Sales (Raw)',
                        data: {json.dumps(raw)},
                        borderColor: 'rgba({r},{g},{b},0.15)',
                        borderWidth: 1,
                        fill: false,
                        pointRadius: 0,
                        tension: 0.1,
                        order: 3
                    }},
                    {{
                        label: '7-Day MA (Weekly Trend)',
                        data: {json.dumps(ma7)},
                        borderColor: 'rgba({r},{g},{b},0.75)',
                        borderWidth: 2,
                        borderDash: [5,3],
                        fill: false,
                        pointRadius: 0,
                        tension: 0.4,
                        order: 2
                    }},
                    {{
                        label: '30-Day MA (Monthly Trend)',
                        data: {json.dumps(ma30)},
                        borderColor: '{colors[i]}',
                        borderWidth: 3,
                        fill: false,
                        pointRadius: 0,
                        tension: 0.4,
                        order: 1
                    }}
                ]
            }},
            options: {{
                responsive: true, animation: false,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{ display: true, position: 'top' }},
                    tooltip: {{
                        filter: i => i.dataset.label !== 'Daily Sales (Raw)',
                        callbacks: {{
                            label: ctx => ctx.parsed.y !== null ? ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + ' units' : null
                        }}
                    }}
                }},
                scales: {{
                    x: {{ ticks: {{ maxTicksLimit: 12, maxRotation: 45 }}, title: {{ display: true, text: 'Date' }} }},
                    y: {{ title: {{ display: true, text: 'Units Sold (All Locations)' }} }}
                }}
            }}
        }});
    }})();
    """

ma_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Moving Average Demand per Product</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:10px; }}
        .insight {{ background:#eaf3fb; border-left:4px solid #2980b9; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a3a4a; line-height:1.7; width:83%; margin:0 auto 30px auto; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:85%; margin:0 auto 40px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; }}
        .legend-key {{ display:flex; flex-wrap:wrap; gap:20px; justify-content:center; font-size:.88rem; margin-bottom:24px; }}
        .leg {{ display:flex; align-items:center; gap:8px; }}
        .lraw  {{ width:36px; height:2px; background:#aaa; opacity:.4; }}
        .l7    {{ width:36px; height:0; border-top:2px dashed #888; }}
        .l30   {{ width:36px; height:3px; background:#333; border-radius:2px; }}
    </style>
</head>
<body>
    <h1>Moving Average Demand Analysis</h1>
    <p class="subtitle">7-Day MA reveals weekly rhythm &nbsp;|&nbsp; 30-Day MA reveals the true long-term demand trend</p>
    <div class="legend-key">
        <div class="leg"><span class="lraw"></span> Raw Daily Sales (faded)</div>
        <div class="leg"><span class="l7"></span> 7-Day Moving Average (dashed)</div>
        <div class="leg"><span class="l30"></span> 30-Day Moving Average (solid bold)</div>
    </div>
    <div class="insight">
        💡 <strong>How to read:</strong>
        When the <em>dashed 7-day MA</em> is above the <em>solid 30-day MA</em>, demand is in a short-term upswing.
        When it dips below, a short-term dip is underway.
        The 30-day MA shows the sustained long-term direction — rising = growing product, flat = stable, falling = declining.
    </div>
    {charts_html}
    <script>{scripts}</script>
</body>
</html>"""

with open('moving_average_demand.html', 'w') as f:
    f.write(ma_html)
print("File 1 done: moving_average_demand.html")

# ─────────────────────────────────────────────────────────────
# FILE 2: seasonality.html
# ─────────────────────────────────────────────────────────────
month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

# Monthly average per product
monthly_avg = defaultdict(lambda: defaultdict(list))
day_of_week_avg = defaultdict(lambda: defaultdict(list))

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        dt = datetime.datetime.strptime(row['Date'], '%Y-%m-%d')
        p = row['Product']
        units = float(row['Units Sold'])
        monthly_avg[p][dt.month].append(units)
        day_of_week_avg[p][row['Day of Week']].append(units)

def avg(lst): return sum(lst)/len(lst) if lst else 0

# Monthly datasets
monthly_datasets = []
for i, p in enumerate(products):
    monthly_datasets.append({
        'label': p,
        'data': [avg(monthly_avg[p].get(m, [])) for m in range(1, 13)],
        'borderColor': colors[i],
        'backgroundColor': colors[i],
        'borderWidth': 2.5,
        'fill': False,
        'tension': 0.3,
        'pointRadius': 5,
        'pointHoverRadius': 7
    })

# Day of week datasets
dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
dow_datasets = []
for i, p in enumerate(products):
    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)
    dow_datasets.append({
        'label': p,
        'data': [avg(day_of_week_avg[p].get(d, [])) for d in dow_order],
        'borderColor': colors[i],
        'backgroundColor': f'rgba({r},{g},{b},0.15)',
        'borderWidth': 2.5,
        'fill': True,
        'tension': 0.3,
        'pointRadius': 5,
        'pointHoverRadius': 7
    })

# Heatmap data: month x dow average (all products combined)
heatmap = defaultdict(lambda: defaultdict(list))
with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        dt = datetime.datetime.strptime(row['Date'], '%Y-%m-%d')
        heatmap[dt.month][row['Day of Week']].append(float(row['Units Sold']))

heatmap_data = []
for month in range(1, 13):
    for di, day in enumerate(dow_order):
        val = avg(heatmap[month].get(day, []))
        heatmap_data.append({'x': month_names[month-1], 'y': day, 'v': round(val, 1)})

seasonality_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Seasonality Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:30px; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:85%; margin:0 auto 40px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; font-size:1.2rem; }}
        p.desc {{ text-align:center; color:#7f8c8d; font-size:.88rem; margin-bottom:16px; }}
        .insight {{ background:#fff8e1; border-left:4px solid #f39c12; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#4a3700; line-height:1.7; width:83%; margin:0 auto 30px auto; }}
        table.heatmap {{ border-collapse:collapse; width:100%; font-size:.8rem; }}
        table.heatmap th, table.heatmap td {{ border:1px solid #ddd; padding:8px; text-align:center; }}
        table.heatmap th {{ background:#2c3e50; color:#fff; }}
    </style>
</head>
<body>
    <h1>Seasonality Analysis</h1>
    <p class="subtitle">How month of year and day of week shape your product demand</p>

    <div class="insight">
        🌦️ <strong>Seasonality</strong> refers to predictable, repeating patterns in demand tied to time — such as higher sales every weekend, or a consistent spike every summer month.
        Understanding seasonality lets you plan inventory, staffing, and ad budgets <em>before</em> the spike hits, not after.
    </div>

    <!-- Chart 1: Monthly seasonality -->
    <div class="chart-box">
        <h3>Monthly Seasonality — Average Daily Units Sold per Month</h3>
        <p class="desc">Which months of the year consistently drive more or fewer sales?</p>
        <canvas id="monthlyChart"></canvas>
    </div>

    <!-- Chart 2: Day of week seasonality -->
    <div class="chart-box">
        <h3>Day-of-Week Seasonality — Average Units Sold per Weekday</h3>
        <p class="desc">Which days of the week are consistently your strongest and weakest?</p>
        <canvas id="dowChart"></canvas>
    </div>

    <script>
        // Monthly chart
        new Chart(document.getElementById('monthlyChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(month_names)},
                datasets: {json.dumps(monthly_datasets)}
            }},
            options: {{
                responsive: true,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{ legend: {{ display: true, position: 'top' }} }},
                scales: {{
                    x: {{ title: {{ display: true, text: 'Month' }} }},
                    y: {{ title: {{ display: true, text: 'Avg Daily Units Sold' }} }}
                }}
            }}
        }});

        // Day of week chart
        new Chart(document.getElementById('dowChart'), {{
            type: 'radar',
            data: {{
                labels: {json.dumps(dow_order)},
                datasets: {json.dumps(dow_datasets)}
            }},
            options: {{
                responsive: true,
                plugins: {{ legend: {{ display: true, position: 'top' }} }},
                scales: {{
                    r: {{ ticks: {{ display: false }}, pointLabels: {{ font: {{ size: 13 }} }} }}
                }}
            }}
        }});
    </script>
</body>
</html>"""

with open('seasonality.html', 'w') as f:
    f.write(seasonality_html)
print("File 2 done: seasonality.html")

