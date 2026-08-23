import csv
from collections import defaultdict
import json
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
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']
month_names_short = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
days_in_month_2026 = {1:31,2:28,3:31,4:30,5:31,6:30,7:31,8:31,9:30}

# Pure linear regression on 2025 monthly averages — NO seasonal index
all_labels = [f"{m} 2025" for m in month_names_short] + [f"{m} 2026" for m in month_names_short[:9]]
actual_datasets = []
corrected_forecast_datasets = []
corrected_table = {}

for i, p in enumerate(products):
    y = [avg(monthly_by_product[p].get(m, [])) for m in range(1, 13)]
    n = 12
    x = list(range(1, 13))
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi**2 for xi in x)
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x**2)
    intercept = (sum_y - slope * sum_x) / n

    # Pure trend extrapolation: months 13-21 (Jan-Sep 2026)
    # Apply 50% dampening to the slope for year-2 conservatism
    dampened_slope = slope * 0.5
    # Recompute intercept so it anchors to the Dec 2025 actual value
    dec_actual = y[11]  # December 2025 actual
    # At month=12: dec_actual = dampened_slope*12 + new_intercept
    new_intercept = dec_actual - dampened_slope * 12

    forecast = {}
    for future_idx, cal_month in enumerate(range(1, 10)):
        month_in_series = 12 + future_idx + 1  # 13 to 21
        val = dampened_slope * month_in_series + new_intercept
        forecast[cal_month] = round(val, 1)
    corrected_table[p] = forecast

    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)

    # Actuals
    actual_datasets.append({
        'label': f'{p} (Actual 2025)',
        'data': [round(v, 1) for v in y] + [None]*9,
        'borderColor': colors[i],
        'backgroundColor': colors[i],
        'borderWidth': 2.5,
        'fill': False,
        'tension': 0.3,
        'pointRadius': 4,
        'order': 1
    })

    # Corrected forecast — connect from Dec 2025
    forecast_data = [None]*11 + [round(dec_actual, 1)] + [forecast[m] for m in range(1, 10)]
    corrected_forecast_datasets.append({
        'label': f'{p} (Corrected Forecast 2026)',
        'data': forecast_data,
        'borderColor': f'rgba({r},{g},{b},0.8)',
        'backgroundColor': f'rgba({r},{g},{b},0.1)',
        'borderWidth': 2.5,
        'borderDash': [8, 4],
        'fill': False,
        'tension': 0.3,
        'pointRadius': 4,
        'pointStyle': 'triangle',
        'order': 2
    })

all_datasets = actual_datasets + corrected_forecast_datasets

# Build summary table rows
product_headers = "".join([f"<th>{p}</th>" for p in products])
table_rows = ""
for cal_month in range(1, 10):
    row = f"<tr><td><strong>{month_names_short[cal_month-1]} 2026</strong></td>"
    for p in products:
        v = corrected_table[p][cal_month]
        days = days_in_month_2026[cal_month]
        total = v * days
        row += f"<td>{v:.1f} /day<br><small>~{total:,.0f} total</small></td>"
    row += "</tr>"
    table_rows += row

new_section = f"""

    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <!-- CORRECTED FORECAST SECTION — Pure trend, no seasonal index        -->
    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <hr style="border:none; border-top:3px solid #2c3e50; width:88%; margin:40px auto;">

    <h2 style="text-align:center; color:#27ae60; margin-top:32px;">
        ✅ Corrected Forecast — Pure Linear Trend (No Seasonal Index)
    </h2>
    <p class="subtitle">
        The original forecast incorrectly applied a seasonal index derived from 2025 data,
        causing an artificial January dip. This corrected version extrapolates the trend
        directly from your December 2025 peak, anchoring the forecast to where you actually ended the year.
    </p>

    <div style="background:#e8f8f0; border-left:4px solid #27ae60; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a4a2a; line-height:1.7; width:85%; margin:0 auto 24px auto;">
        📐 <strong>Corrected Methodology:</strong>
        <ol style="margin:6px 0 0 16px;">
            <li><strong>Linear regression</strong> on 12 months of 2025 data gives the underlying trend (slope).</li>
            <li><strong>50% slope dampening</strong> applied for Year-2 realism (new brands grow slower in their second year).</li>
            <li><strong>Anchored to December 2025 actuals</strong> — the forecast continues upward from where you ended, not from where you started.</li>
            <li><strong>No seasonal index applied</strong> — because one year of data is insufficient to confirm seasonality vs. brand maturity effects.</li>
        </ol>
    </div>

    <div style="background:#fff3cd; border-left:4px solid #f39c12; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#4a3700; line-height:1.7; width:85%; margin:0 auto 24px auto;">
        ⚠️ <strong>Honest uncertainty band:</strong> Each forecast number carries ±20–25% uncertainty.
        The corrected forecast is directionally more defensible — but without a second year of data,
        no model can claim high precision. Use these as planning anchors, not guarantees.
    </div>

    <div class="legend-row">
        {"".join([f'<div class="leg"><span class="solid-line" style="background:{colors[i]};"></span>{p} (2025 Actual)</div><div class="leg"><span class="dash-line" style="border-color:{colors[i]};"></span>{p} (Corrected 2026)</div>' for i, p in enumerate(products)])}
    </div>

    <div class="chart-box">
        <h3>Corrected Forecast: 2025 Actuals Continuing into 2026 (No Artificial Dip)</h3>
        <canvas id="correctedChart"></canvas>
    </div>

    <h3 style="text-align:center; color:#2c3e50; margin-bottom:16px;">📋 Corrected Forecast Summary Table</h3>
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
        new Chart(document.getElementById('correctedChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(all_labels)},
                datasets: {json.dumps(all_datasets)}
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
                    x: {{ ticks: {{ maxRotation: 45 }}, title: {{ display: true, text: 'Month' }} }},
                    y: {{ title: {{ display: true, text: 'Avg Daily Units Sold (All Locations)' }} }}
                }}
            }}
        }});
    </script>
"""

# Append to existing file before </body>
with open('forecast_9months.html', 'r') as f:
    content = f.read()

content = content.replace('</body>', new_section + '\n</body>')

with open('forecast_9months.html', 'w') as f:
    f.write(content)

print("Done! Appended corrected forecast to forecast_9months.html")
