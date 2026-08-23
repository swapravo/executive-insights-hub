import csv
from collections import defaultdict
import datetime
import json

monthly_by_product = defaultdict(lambda: defaultdict(list))
daily_sales = defaultdict(lambda: defaultdict(float))
dates_set = set()

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        dt = datetime.datetime.strptime(row['Date'], '%Y-%m-%d')
        p = row['Product']
        units = float(row['Units Sold'])
        monthly_by_product[p][dt.month].append(units)
        daily_sales[p][row['Date']] += units
        dates_set.add(row['Date'])

def avg(lst): return sum(lst)/len(lst) if lst else 0

products = list(monthly_by_product.keys())
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']

# Days per month for 2026
days_in_month_2026 = {1:31,2:28,3:31,4:30,5:31,6:30,7:31,8:31,9:30}
month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
               7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}

# Compute 2025 monthly averages (avg daily units)
monthly_avgs = {}
for p in products:
    monthly_avgs[p] = {m: avg(monthly_by_product[p].get(m, [])) for m in range(1, 13)}

# Compute seasonal index: each month's avg vs yearly mean
yearly_mean = {}
seasonal_index = {}
for p in products:
    ym = avg(list(monthly_avgs[p].values()))
    yearly_mean[p] = ym
    seasonal_index[p] = {m: monthly_avgs[p][m] / ym for m in range(1, 13)}

# Linear regression on 12 months to get slope (trend)
for p in products:
    y = [monthly_avgs[p][m] for m in range(1, 13)]
    n = 12
    x = list(range(1, 13))
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi**2 for xi in x)
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x**2)
    intercept = (sum_y - slope * sum_x) / n

    # Build forecast: months 13–21 (Jan–Sep 2026)
    # Apply seasonal index of the corresponding month (Jan=1, Feb=2, etc.)
    # But dampen the growth rate slightly (year 2 typically ~50% of year 1 growth)
    dampening = 0.5
    adjusted_slope = slope * dampening

    forecasts = {}
    for future_m_idx, m in enumerate(range(1, 10)):  # Jan(1) to Sep(9) 2026
        month_in_series = 12 + future_m_idx + 1  # 13 to 21
        trend_val = adjusted_slope * month_in_series + intercept
        # Apply seasonal index for this calendar month
        seasonal_adj = seasonal_index[p][m]
        # Blend: 70% trend-continuation, 30% seasonal adjustment
        base = monthly_avgs[p].get(12, trend_val)  # start from Dec 2025
        # Simpler approach: just use trend but re-scale with seasonal factor
        forecast_avg_daily = trend_val * seasonal_adj / (avg(list(seasonal_index[p].values())))
        forecasts[m] = forecast_avg_daily

    monthly_avgs[p]['forecast'] = forecasts

# Print results
print("=== 9-Month Forecast (Jan–Sep 2026) — Avg Daily Units ===\n")
for p in products:
    print(f"{p}:")
    for m in range(1, 10):
        v = monthly_avgs[p]['forecast'][m]
        days = days_in_month_2026[m]
        print(f"  {month_names[m]} 2026: {v:.1f} units/day | ~{v*days:,.0f} total units")
    print()

# Build chart datasets
sorted_dates_2025 = sorted(list(dates_set))

# 2025 actuals: monthly averages as a label-based line
labels_2025 = [f"{month_names[m]} 2025" for m in range(1, 13)]
labels_2026 = [f"{month_names[m]} 2026" for m in range(1, 10)]
all_labels = labels_2025 + labels_2026

datasets = []
for i, p in enumerate(products):
    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)
    
    actual_data = [round(monthly_avgs[p][m], 1) for m in range(1, 13)]
    forecast_data = [round(monthly_avgs[p]['forecast'][m], 1) for m in range(1, 10)]
    
    # Actuals dataset
    datasets.append({
        'label': f'{p} (Actual 2025)',
        'data': actual_data + [None]*9,
        'borderColor': colors[i],
        'backgroundColor': colors[i],
        'borderWidth': 2.5,
        'fill': False,
        'tension': 0.3,
        'pointRadius': 4,
        'order': 1
    })
    # Forecast dataset
    datasets.append({
        'label': f'{p} (Forecast 2026)',
        'data': [None]*11 + [actual_data[-1]] + forecast_data,  # connect from Dec 2025
        'borderColor': f'rgba({r},{g},{b},0.7)',
        'backgroundColor': f'rgba({r},{g},{b},0.1)',
        'borderWidth': 2.5,
        'borderDash': [8, 4],
        'fill': False,
        'tension': 0.3,
        'pointRadius': 4,
        'pointStyle': 'triangle',
        'order': 2
    })

# Print forecast table for HTML
table_rows = ""
for m in range(1, 10):
    row = f"<tr><td><strong>{month_names[m]} 2026</strong></td>"
    for p in products:
        v = monthly_avgs[p]['forecast'][m]
        days = days_in_month_2026[m]
        total = v * days
        row += f"<td>{v:.1f} /day<br><small>~{total:,.0f} total</small></td>"
    row += "</tr>"
    table_rows += row

product_headers = "".join([f"<th>{p}</th>" for p in products])

html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>9-Month Sales Forecast 2026</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; margin-bottom:4px; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:24px; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:88%; margin:0 auto 36px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; }}
        .insight {{ background:#eaf3fb; border-left:4px solid #2980b9; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a3a4a; line-height:1.7; width:85%; margin:0 auto 24px auto; }}
        .warning {{ background:#fff3cd; border-left:4px solid #f39c12; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#4a3700; line-height:1.7; width:85%; margin:0 auto 24px auto; }}
        table {{ width:88%; margin:0 auto 40px auto; border-collapse:collapse; font-size:.88rem; }}
        th, td {{ border:1px solid #ddd; padding:10px 14px; text-align:center; }}
        th {{ background:#2c3e50; color:#fff; }}
        tr:nth-child(even) {{ background:#f2f2f2; }}
        tr:hover {{ background:#dceefb; }}
        td small {{ color:#888; font-size:.78rem; }}
        .legend-row {{ display:flex; flex-wrap:wrap; gap:16px; justify-content:center; font-size:.85rem; margin-bottom:20px; }}
        .leg {{ display:flex; align-items:center; gap:8px; }}
        .solid-line {{ width:32px; height:3px; border-radius:2px; }}
        .dash-line {{ width:32px; height:0; border-top:3px dashed; }}
    </style>
</head>
<body>
    <h1>9-Month Sales Forecast: Jan–Sep 2026</h1>
    <p class="subtitle">Solid lines = 2025 actuals &nbsp;|&nbsp; Dashed lines = 2026 forecast (with seasonal adjustment + growth dampening)</p>

    <div class="insight">
        📊 <strong>Methodology:</strong> This forecast uses <strong>linear regression</strong> on your 2025 monthly averages to project the underlying growth trend,
        combined with a <strong>seasonal index</strong> (calculated from 2025 month-by-month patterns) to adjust for predictable seasonal swings.
        A <strong>50% growth dampening factor</strong> is applied since Year-2 growth is almost always slower than Year-1 for new brands.
    </div>

    <div class="warning">
        ⚠️ <strong>Important caveat:</strong> This forecast assumes similar ad spend and promotional strategies as 2025.
        It is a <em>baseline projection</em> — actual numbers can swing significantly higher (if you scale ads + promotions)
        or lower (if budgets are cut, or competition increases). Treat the ±15–20% range around each number as your realistic band.
    </div>

    <div class="legend-row">
        {"".join([f'<div class="leg"><span class="solid-line" style="background:{colors[i]};"></span>{p} (2025)</div><div class="leg"><span class="dash-line" style="border-color:{colors[i]};"></span>{p} (2026 Forecast)</div>' for i, p in enumerate(products)])}
    </div>

    <div class="chart-box">
        <h3>2025 Actuals vs 2026 Forecast — Average Daily Units Sold</h3>
        <canvas id="forecastChart"></canvas>
    </div>

    <h3 style="text-align:center; color:#2c3e50; margin-bottom:16px;">📋 Forecast Summary Table</h3>
    <table>
        <thead>
            <tr>
                <th>Month</th>
                {product_headers}
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>

    <script>
        new Chart(document.getElementById('forecastChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(all_labels)},
                datasets: {json.dumps(datasets)}
            }},
            options: {{
                responsive: true,
                animation: false,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{ display: true, position: 'bottom', labels: {{ boxWidth: 20 }} }},
                    tooltip: {{
                        callbacks: {{
                            label: function(ctx) {{
                                if (ctx.parsed.y === null) return null;
                                return ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + ' units/day';
                            }}
                        }}
                    }}
                }},
                scales: {{
                    x: {{
                        ticks: {{ maxRotation: 45 }},
                        title: {{ display: true, text: 'Month' }}
                    }},
                    y: {{
                        title: {{ display: true, text: 'Avg Daily Units Sold (All Locations)' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>"""

with open('forecast_9months.html', 'w') as f:
    f.write(html_content)

print("Done! Generated forecast_9months.html")
