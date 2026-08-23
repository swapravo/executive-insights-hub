import csv
from collections import defaultdict
import json
import datetime

# ── Load full dataset ──────────────────────────────────────────────────────
daily_sales = defaultdict(lambda: defaultdict(float))
with open('freshbite_foods_demand_forecasting_2023_2026_H1.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        daily_sales[row['Product']][row['Date']] += float(row['Units Sold'])

def avg(lst): return sum(lst)/len(lst) if lst else 0

products = ['Chips 100g', 'Butter Biscuits 200g', 'Instant Noodles Pack', 'Mango Juice 1L']
colors   = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']
days_in_month = {1:31,2:28,3:31,4:30,5:31,6:30}

monthly = defaultdict(lambda: defaultdict(list))
for p in products:
    for d, u in daily_sales[p].items():
        dt = datetime.datetime.strptime(d, '%Y-%m-%d')
        monthly[p][(dt.year, dt.month)].append(u)

# ── 3-Year Forecast: Linear regression on 36 months (Jan 2023 → Dec 2025) ─
# + proper seasonal index from 3 years of data
forecast_3yr = defaultdict(dict)
forecast_1yr = defaultdict(dict)  # original 1-yr corrected forecast for comparison
seasonal_indices = defaultdict(dict)

for p in products:
    # ── 3-year regression (36 data points) ──────────────────────────────
    series_36 = []
    for yr in [2023, 2024, 2025]:
        for m in range(1, 13):
            series_36.append(avg(monthly[p].get((yr, m), [])))

    n = 36
    x = list(range(1, 37))
    sum_x  = sum(x)
    sum_y  = sum(series_36)
    sum_xy = sum(xi*yi for xi,yi in zip(x,series_36))
    sum_x2 = sum(xi**2 for xi in x)
    slope     = (n*sum_xy - sum_x*sum_y) / (n*sum_x2 - sum_x**2)
    intercept = (sum_y - slope*sum_x) / n

    # Seasonal index: for each calendar month, average the ratio
    # (actual / trend_fitted) across all 3 years
    month_ratios = defaultdict(list)
    for idx, val in enumerate(series_36):
        fitted = slope*(idx+1) + intercept
        cal_month = (idx % 12) + 1
        if fitted > 0:
            month_ratios[cal_month].append(val / fitted)
    seasonal_idx = {m: avg(month_ratios[m]) for m in range(1, 13)}
    seasonal_indices[p] = seasonal_idx

    # Forecast Jan-Jun 2026 (series positions 37-42)
    for fi, cal_m in enumerate(range(1, 7)):
        series_pos = 37 + fi
        trend_val  = slope * series_pos + intercept
        forecast_3yr[p][cal_m] = round(trend_val * seasonal_idx[cal_m], 1)

    # ── Original 1-year forecast (from 2025 only, anchored to Dec 2025) ──
    y25 = [avg(monthly[p].get((2025,m),[])) for m in range(1,13)]
    n12 = 12; x12 = list(range(1,13))
    sx=sum(x12); sy=sum(y25); sxy=sum(a*b for a,b in zip(x12,y25)); sx2=sum(a**2 for a in x12)
    sl25 = (n12*sxy - sx*sy)/(n12*sx2 - sx**2)
    dec25 = avg(monthly[p].get((2025,12),[]))
    ds25 = sl25 * 0.5
    ic25 = dec25 - ds25*12
    for fi, cal_m in enumerate(range(1,7)):
        forecast_1yr[p][cal_m] = round(ds25*(13+fi) + ic25, 1)

# ── Print comparison ───────────────────────────────────────────────────────
print("=== 1-Year vs 3-Year Forecast vs Actual (Jan-Jun 2026) ===")
month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun'}
for p in products:
    print(f"\n{p}:")
    mape1=[];  mape3=[]
    for cm in range(1,7):
        actual   = avg(monthly[p].get((2026,cm),[]))
        f1       = forecast_1yr[p][cm]
        f3       = forecast_3yr[p][cm]
        err1     = f1 - actual
        err3     = f3 - actual
        pct1     = err1/actual*100
        pct3     = err3/actual*100
        mape1.append(abs(pct1)); mape3.append(abs(pct3))
        print(f"  {month_names[cm]}: Actual={actual:.1f} | 1-yr={f1:.1f}({pct1:+.1f}%) | 3-yr={f3:.1f}({pct3:+.1f}%)")
    print(f"  MAPE — 1-yr: {avg(mape1):.1f}% | 3-yr: {avg(mape3):.1f}%  ({'BETTER' if avg(mape3)<avg(mape1) else 'WORSE'})")

# ── Build HTML chart data ──────────────────────────────────────────────────
# All month labels: Jan 2023 → Jun 2026
all_month_keys = [(yr,m) for yr in [2023,2024,2025] for m in range(1,13)] + [(2026,m) for m in range(1,7)]
all_labels = [f"{datetime.date(y,m,1).strftime('%b %Y')}" for y,m in all_month_keys]
jan2026_idx = 36  # index of Jan 2026 in the array

charts_html = ""
scripts = ""

for i, p in enumerate(products):
    r,g,b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)
    chart_id = f"chart_{i}"

    actual_full = [round(avg(monthly[p].get(k,[])),1) for k in all_month_keys]

    # 1-yr forecast line: None until Dec 2025 bridge, then values
    f1_line = [None]*len(all_month_keys)
    f1_line[35] = actual_full[35]  # Dec 2025 bridge
    for fi, cm in enumerate(range(1,7)):
        f1_line[36+fi] = forecast_1yr[p][cm]

    # 3-yr forecast line
    f3_line = [None]*len(all_month_keys)
    f3_line[35] = actual_full[35]  # Dec 2025 bridge
    for fi, cm in enumerate(range(1,7)):
        f3_line[36+fi] = forecast_3yr[p][cm]

    # Error lines (for 2026 only)
    err1_line = [None]*len(all_month_keys)
    err3_line = [None]*len(all_month_keys)
    for fi, cm in enumerate(range(1,7)):
        actual_v = avg(monthly[p].get((2026,cm),[]))
        err1_line[36+fi] = round(forecast_1yr[p][cm] - actual_v, 1)
        err3_line[36+fi] = round(forecast_3yr[p][cm] - actual_v, 1)

    mape1 = avg([abs((forecast_1yr[p][cm] - avg(monthly[p].get((2026,cm),[]))) / avg(monthly[p].get((2026,cm),[]))) * 100 for cm in range(1,7)])
    mape3 = avg([abs((forecast_3yr[p][cm] - avg(monthly[p].get((2026,cm),[]))) / avg(monthly[p].get((2026,cm),[]))) * 100 for cm in range(1,7)])
    improvement = mape1 - mape3
    badge_color = "#27ae60" if improvement > 0 else "#e74c3c"

    charts_html += f"""
    <div class="chart-box">
        <h3>{p}</h3>
        <div class="badges">
            <span class="badge grey">1-Year Forecast MAPE: <strong>{mape1:.1f}%</strong></span>
            <span class="badge" style="background:{badge_color}22; border:1px solid {badge_color};">3-Year Forecast MAPE: <strong style="color:{badge_color};">{mape3:.1f}%</strong></span>
            <span class="badge" style="background:#2c3e5022; border:1px solid #2c3e50;">Error Reduction: <strong>{"↓" if improvement>0 else "↑"}{abs(improvement):.1f}pp</strong></span>
        </div>
        <canvas id="{chart_id}" height="100"></canvas>
    </div>
    """

    scripts += f"""
    (function() {{
        var shadingPlugin = {{
            id: 'shading_{i}',
            beforeDraw(chart) {{
                var ctx = chart.ctx;
                var xs = chart.scales.x, ys = chart.scales.y;
                var sx = xs.getPixelForValue({jan2026_idx - 1});
                var ex = xs.getPixelForValue(xs.max);
                ctx.save();
                ctx.fillStyle = 'rgba(200,220,255,0.18)';
                ctx.fillRect(sx, ys.top, ex-sx, ys.bottom-ys.top);
                // Label
                ctx.fillStyle = 'rgba(41,128,185,0.5)';
                ctx.font = '11px sans-serif';
                ctx.fillText('← Forecast Window →', sx+8, ys.top+16);
                ctx.restore();
            }}
        }};
        new Chart(document.getElementById('{chart_id}').getContext('2d'), {{
            plugins: [shadingPlugin],
            type: 'line',
            data: {{
                labels: {json.dumps(all_labels)},
                datasets: [
                    {{
                        label: 'Actual Sales',
                        data: {json.dumps(actual_full)},
                        borderColor: '{colors[i]}',
                        borderWidth: 2.5,
                        fill: false,
                        tension: 0.3,
                        pointRadius: 2,
                        order: 1
                    }},
                    {{
                        label: '3-Year Forecast (NEW)',
                        data: {json.dumps(f3_line)},
                        borderColor: '#27ae60',
                        borderWidth: 2.5,
                        borderDash: [6,3],
                        fill: false,
                        tension: 0.3,
                        pointRadius: 4,
                        pointStyle: 'triangle',
                        order: 2
                    }},
                    {{
                        label: '1-Year Forecast (OLD)',
                        data: {json.dumps(f1_line)},
                        borderColor: '#95a5a6',
                        borderWidth: 2,
                        borderDash: [4,4],
                        fill: false,
                        tension: 0.3,
                        pointRadius: 3,
                        pointStyle: 'rect',
                        order: 3
                    }},
                    {{
                        label: '3-Yr Error (+ over / - under)',
                        data: {json.dumps(err3_line)},
                        borderColor: '#27ae60',
                        backgroundColor: 'rgba(39,174,96,0.15)',
                        borderWidth: 1.5,
                        borderDash: [2,2],
                        fill: true,
                        pointRadius: 3,
                        order: 4,
                        yAxisID: 'yErr'
                    }},
                    {{
                        label: '1-Yr Error (+ over / - under)',
                        data: {json.dumps(err1_line)},
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231,76,60,0.10)',
                        borderWidth: 1.5,
                        borderDash: [2,2],
                        fill: true,
                        pointRadius: 3,
                        order: 5,
                        yAxisID: 'yErr'
                    }}
                ]
            }},
            options: {{
                responsive: true, animation: false,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{ display: true, position: 'top' }},
                    tooltip: {{
                        callbacks: {{
                            label: ctx => ctx.parsed.y !== null ? ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + (ctx.dataset.yAxisID === 'yErr' ? ' units err' : ' units/day') : null
                        }}
                    }}
                }},
                scales: {{
                    x: {{ ticks: {{ maxTicksLimit: 22, maxRotation: 45 }}, title: {{ display:true, text:'Month' }} }},
                    y: {{ position:'left', title: {{ display:true, text:'Avg Daily Units Sold' }} }},
                    yErr: {{ position:'right', title: {{ display:true, text:'Error (units/day)' }}, grid: {{ drawOnChartArea:false }}, ticks: {{ color:'#666' }} }}
                }}
            }}
        }});
    }})();
    """

html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>3-Year vs 1-Year Forecast Accuracy</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; margin-bottom:4px; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:20px; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:88%; margin:0 auto 40px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; }}
        .insight {{ background:#eaf3fb; border-left:4px solid #2980b9; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a3a4a; line-height:1.7; width:85%; margin:0 auto 24px auto; }}
        .badges {{ display:flex; flex-wrap:wrap; gap:10px; justify-content:center; margin-bottom:16px; }}
        .badge {{ padding:5px 14px; border-radius:20px; font-size:.82rem; background:#f0f0f0; border:1px solid #ccc; }}
        .grey {{ background:#f0f0f0; border:1px solid #ccc; }}
        .legend-key {{ display:flex; flex-wrap:wrap; gap:20px; justify-content:center; font-size:.85rem; margin-bottom:20px; }}
        .leg {{ display:flex; align-items:center; gap:8px; }}
        .lsolid {{ width:32px; height:3px; border-radius:2px; }}
        .ldash-green {{ width:32px; height:0; border-top:3px dashed #27ae60; }}
        .ldash-grey  {{ width:32px; height:0; border-top:3px dashed #95a5a6; }}
    </style>
</head>
<body>
    <h1>Does More Data = Better Forecast?</h1>
    <p class="subtitle">3-Year Model (2023–2025) vs Original 1-Year Model (2025 only) &nbsp;|&nbsp; Compared against Jan–Jun 2026 actuals</p>

    <div class="insight">
        📐 <strong>3-Year Methodology improvements:</strong>
        <ol style="margin:6px 0 0 16px; line-height:1.9;">
            <li><strong>36-month linear regression</strong> (vs 12-month) — much more stable trend estimate, less influenced by any single year's anomaly.</li>
            <li><strong>Proper seasonal index</strong> — calculated by averaging each calendar month's ratio vs its trend-fitted value across all 3 years. 3 data points per month (vs 1) makes the seasonality signal far more reliable.</li>
            <li><strong>No artificial anchoring to Dec 2025</strong> — the trend is continuous across 36 months, so the forecast follows the real multi-year trajectory rather than extrapolating from one year's endpoint.</li>
        </ol>
    </div>

    <div class="legend-key">
        <div class="leg"><span class="lsolid" style="background:#555;"></span> Actual Sales</div>
        <div class="leg"><span class="ldash-green"></span> 3-Year Forecast (New)</div>
        <div class="leg"><span class="ldash-grey"></span> 1-Year Forecast (Old)</div>
        <div class="leg"><span class="lsolid" style="background:#27ae60; opacity:.5;"></span> 3-Yr Error band</div>
        <div class="leg"><span class="lsolid" style="background:#e74c3c; opacity:.5;"></span> 1-Yr Error band</div>
    </div>

    {charts_html}
    <script>{scripts}</script>
</body>
</html>"""

with open('forecast_3yr_vs_1yr.html','w') as f:
    f.write(html)
print("Done! Generated forecast_3yr_vs_1yr.html")
