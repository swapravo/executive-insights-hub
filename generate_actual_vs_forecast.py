import csv
from collections import defaultdict
import json
import datetime

# ── Load 2023-2025 actual data ──────────────────────────────────────────────
monthly_by_product_all = defaultdict(lambda: defaultdict(list))   # (year, month) -> [units]
monthly_by_product_2025 = defaultdict(lambda: defaultdict(list))  # month -> [units]

with open('freshbite_foods_demand_forecasting_2023_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        dt = datetime.datetime.strptime(row['Date'].strip(), '%Y-%m-%d')
        p = row['Product']
        units = float(row['Units Sold'])
        monthly_by_product_all[p][(dt.year, dt.month)].append(units)
        if dt.year == 2025:
            monthly_by_product_2025[p][dt.month].append(units)

def avg(lst): return round(sum(lst)/len(lst), 2) if lst else 0

products = sorted(set(
    p for p in monthly_by_product_all.keys()
))
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']

month_names = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]
days_in_month = {1:31,2:28,3:31,4:30,5:31,6:30,
                 7:31,8:31,9:30,10:31,11:30,12:31}

# ── Generate ALL labels (Jan 2023 → Dec 2025) ────────────────────────────────
all_labels = []
actual_map = {}  # p -> list of avg daily values aligned with all_labels
for yr in [2023, 2024, 2025]:
    for mo in range(1, 13):
        lbl = f"{month_names[mo-1]} {yr}"
        all_labels.append(lbl)
        for p in products:
            if p not in actual_map:
                actual_map[p] = []
            vals = monthly_by_product_all[p].get((yr, mo), [])
            actual_map[p].append(avg(vals) if vals else None)

# ── Corrected Forecast (Jan–Sep 2026) ────────────────────────────────────────
# Anchored to Dec 2025, dampened linear regression on 2025 only
forecast_labels = [f"{month_names[m-1]} 2026" for m in range(1, 10)]
all_labels_ext = all_labels + forecast_labels

forecast_map = {}
for p in products:
    y = [avg(monthly_by_product_2025[p].get(m, [])) for m in range(1, 13)]
    n = 12
    x = list(range(1, 13))
    sum_x, sum_y = sum(x), sum(y)
    sum_xy = sum(xi*yi for xi,yi in zip(x,y))
    sum_x2 = sum(xi**2 for xi in x)
    slope = (n*sum_xy - sum_x*sum_y) / (n*sum_x2 - sum_x**2)

    dec_actual = y[11]
    dampened_slope = slope * 0.5
    new_intercept = dec_actual - dampened_slope * 12

    forecast_vals = []
    for future_idx, cal_month in enumerate(range(1, 10)):
        month_in_series = 12 + future_idx + 1
        val = round(dampened_slope * month_in_series + new_intercept, 2)
        forecast_vals.append(val)
    forecast_map[p] = forecast_vals

# ── Build chart datasets ──────────────────────────────────────────────────────
total_points = len(all_labels_ext)
datasets = []

for i, p in enumerate(products):
    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)

    # Actuals: 36 months (2023-2025) + None for 9 forecast months
    actual_data = actual_map[p] + [None]*9
    # Connect bridge: last actual (Dec 2025) + 9 forecast months
    dec_val = actual_map[p][-1]
    forecast_data = [None]*35 + [dec_val] + forecast_map[p]

    datasets.append({
        'label': f'{p} — Actual',
        'data': actual_data,
        'borderColor': colors[i],
        'backgroundColor': colors[i],
        'borderWidth': 2.5,
        'fill': False,
        'tension': 0.3,
        'pointRadius': 3,
        'order': 1
    })
    datasets.append({
        'label': f'{p} — Forecast (2026)',
        'data': forecast_data,
        'borderColor': f'rgba({r},{g},{b},0.6)',
        'backgroundColor': f'rgba({r},{g},{b},0.08)',
        'borderWidth': 2.5,
        'borderDash': [8, 4],
        'fill': False,
        'tension': 0.3,
        'pointRadius': 3,
        'pointStyle': 'triangle',
        'order': 2
    })

# ── Error table: compare forecast vs actuals where we now have Jan-Sep 2026 data ─
# The new CSV only goes to 2025-12-31, so we don't have 2026 actuals yet.
# But we can compare the ORIGINAL 2025-only forecast vs the 3-year actuals
# for the OVERLAP period — i.e., how well does the 2025-only model predict 2024?
# We'll do a "hindcast" check: train on 2025, predict 2024, compare.
print("=== Hindcast validation: train on 2025, predict 2024 ===")
for p in products:
    y_2025 = [avg(monthly_by_product_all[p].get((2025, m), [])) for m in range(1, 13)]
    n = 12
    x = list(range(1, 13))
    sum_x, sum_y = sum(x), sum(y_2025)
    sum_xy = sum(xi*yi for xi,yi in zip(x,y_2025))
    sum_x2 = sum(xi**2 for xi in x)
    slope = (n*sum_xy - sum_x*sum_y) / (n*sum_x2 - sum_x**2)
    intercept = (sum_y - slope*sum_x) / n

    print(f"\n{p} (2025 regression → 2024 hindcast):")
    total_err = 0
    for m in range(1, 13):
        predicted = slope*(m-12) + intercept  # m-12 to extrapolate backward
        actual = avg(monthly_by_product_all[p].get((2024, m), []))
        err = abs(predicted - actual)
        pct = (err/actual*100) if actual else 0
        total_err += pct
        print(f"  {month_names[m-1]} 2024: Predicted={predicted:.1f}, Actual={actual:.1f}, Error={pct:.1f}%")
    print(f"  Avg Error: {total_err/12:.1f}%")

# ── Build error table for HTML ─────────────────────────────────────────────────
error_rows = {}
for p in products:
    y_2025 = [avg(monthly_by_product_all[p].get((2025, m), [])) for m in range(1, 13)]
    n = 12
    x = list(range(1, 13))
    sum_x, sum_y = sum(x), sum(y_2025)
    sum_xy = sum(xi*yi for xi,yi in zip(x,y_2025))
    sum_x2 = sum(xi**2 for xi in x)
    slope = (n*sum_xy - sum_x*sum_y) / (n*sum_x2 - sum_x**2)
    intercept = (sum_y - slope*sum_x) / n
    error_rows[p] = []
    for m in range(1, 13):
        predicted = slope*(m-12) + intercept
        actual = avg(monthly_by_product_all[p].get((2024, m), []))
        err_pct = round((abs(predicted - actual)/actual)*100, 1) if actual else None
        error_rows[p].append((predicted, actual, err_pct))

product_headers = "".join([f'<th colspan="3">{p}</th>' for p in products])
sub_headers = "<th>Month</th>" + "".join(["<th>Predicted</th><th>Actual</th><th>Error%</th>" for _ in products])
table_rows_html = ""
for m_idx in range(12):
    row = f"<tr><td><strong>{month_names[m_idx]} 2024</strong></td>"
    for p in products:
        pred, act, err = error_rows[p][m_idx]
        color = "#c0392b" if err and err > 15 else ("#f39c12" if err and err > 8 else "#27ae60")
        row += f"<td>{pred:.1f}</td><td>{act:.1f}</td><td style='color:{color};font-weight:bold'>{err}%</td>"
    row += "</tr>"
    table_rows_html += row

html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Actual vs Forecast — 2023 to 2026</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; margin-bottom:4px; }}
        h2 {{ text-align:center; color:#2c3e50; margin-top:40px; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:24px; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:90%; margin:0 auto 36px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; }}
        .insight {{ background:#eaf3fb; border-left:4px solid #2980b9; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a3a4a; line-height:1.7; width:86%; margin:0 auto 24px auto; }}
        table {{ width:92%; margin:0 auto 40px auto; border-collapse:collapse; font-size:.82rem; }}
        th, td {{ border:1px solid #ddd; padding:8px 10px; text-align:center; }}
        th {{ background:#2c3e50; color:#fff; }}
        tr:nth-child(even) {{ background:#f5f5f5; }}
        tr:hover {{ background:#dceefb; }}
        .legend-note {{ text-align:center; font-size:.82rem; color:#888; margin-bottom:8px; }}
    </style>
</head>
<body>
    <h1>Actual Sales vs Forecast — Full Picture</h1>
    <p class="subtitle">3 years of actual data (2023–2025) shown alongside the corrected 2026 forecast</p>

    <div class="insight">
        📌 <strong>Solid lines</strong> = actual monthly average daily units sold (from the extended dataset: 2023–2025).<br>
        📌 <strong>Dashed lines</strong> = corrected 2026 forecast (pure linear trend anchored to Dec 2025, 50% dampened slope).<br>
        📌 The <strong>error validation table</strong> below shows how accurate a 2025-trained model would have been at predicting 2024 — giving you a real sense of the model's precision.
    </div>

    <div class="chart-box">
        <h3>2023–2025 Actuals + 2026 Corrected Forecast</h3>
        <canvas id="mainChart"></canvas>
    </div>

    <h2>🔍 Hindcast Validation: How Accurate Is the Model?</h2>
    <p class="subtitle">We trained the model on 2025 data and predicted 2024 — then compared against the 2024 actuals to measure error.</p>
    <p class="legend-note">🟢 &lt;8% error &nbsp;|&nbsp; 🟡 8–15% error &nbsp;|&nbsp; 🔴 &gt;15% error</p>

    <table>
        <thead>
            <tr>
                <th rowspan="2">Month</th>
                {product_headers}
            </tr>
            <tr>{sub_headers.replace("<th>Month</th>","")}</tr>
        </thead>
        <tbody>
            {table_rows_html}
        </tbody>
    </table>

    <script>
        new Chart(document.getElementById('mainChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(all_labels_ext)},
                datasets: {json.dumps(datasets)}
            }},
            options: {{
                responsive: true,
                animation: false,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{ display: true, position: 'bottom', labels: {{ boxWidth: 20, font: {{ size: 11 }} }} }},
                    tooltip: {{
                        callbacks: {{
                            label: ctx => ctx.parsed.y !== null
                                ? ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + ' units/day'
                                : null
                        }},
                        filter: item => item.parsed.y !== null
                    }}
                }},
                scales: {{
                    x: {{ ticks: {{ maxTicksLimit: 18, maxRotation: 45 }}, title: {{ display: true, text: 'Month' }} }},
                    y: {{ title: {{ display: true, text: 'Avg Daily Units Sold (All Locations)' }} }}
                }}
            }}
        }});
    </script>
</body>
</html>"""

with open('actual_vs_forecast.html', 'w') as f:
    f.write(html_content)

print("Done! Generated actual_vs_forecast.html")
