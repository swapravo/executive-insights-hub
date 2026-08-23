import csv
from collections import defaultdict
import json
import datetime

# ── Load full dataset ──────────────────────────────────────────────────────
daily_sales = defaultdict(lambda: defaultdict(float))
dates_set = set()

with open('freshbite_foods_demand_forecasting_2023_2026_H1.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        date_str = row['Date']
        p = row['Product']
        units = float(row['Units Sold'])
        daily_sales[p][date_str] += units
        dates_set.add(date_str)

def avg(lst): return sum(lst)/len(lst) if lst else 0

products = ['Chips 100g', 'Butter Biscuits 200g', 'Instant Noodles Pack', 'Mango Juice 1L']
colors   = ['#e74c3c',    '#2980b9',               '#f39c12',              '#27ae60']

# ── Aggregate monthly actual averages ─────────────────────────────────────
monthly_actual = defaultdict(lambda: defaultdict(list))
for p in products:
    for date_str, units in daily_sales[p].items():
        dt = datetime.datetime.strptime(date_str, '%Y-%m-%d')
        key = (dt.year, dt.month)
        monthly_actual[p][key].append(units)

# Build sorted month keys for actuals (2023-01 → 2026-06)
all_month_keys = sorted(set(k for p in products for k in monthly_actual[p].keys()))
all_month_labels = [f"{datetime.date(y,m,1).strftime('%b %Y')}" for y,m in all_month_keys]

# ── Rebuild corrected forecast from 2025 data only ────────────────────────
# 1) Linear regression on 2025 monthly averages
monthly_2025 = defaultdict(dict)
for p in products:
    for m in range(1, 13):
        vals = monthly_actual[p].get((2025, m), [])
        monthly_2025[p][m] = avg(vals)

# Corrected forecast: anchored to Dec 2025, dampened slope
forecast_monthly = defaultdict(dict)
for p in products:
    y_vals = [monthly_2025[p][m] for m in range(1, 13)]
    n = 12
    x_vals = list(range(1, 13))
    sum_x  = sum(x_vals)
    sum_y  = sum(y_vals)
    sum_xy = sum(xi*yi for xi,yi in zip(x_vals,y_vals))
    sum_x2 = sum(xi**2 for xi in x_vals)
    slope     = (n*sum_xy - sum_x*sum_y) / (n*sum_x2 - sum_x**2)
    dec_actual = monthly_2025[p][12]
    dampened_slope = slope * 0.5
    new_intercept  = dec_actual - dampened_slope * 12
    # Forecast Jan–Jun 2026 (months 13–18 in the series)
    for future_idx, cal_month in enumerate(range(1, 7)):
        series_pos = 13 + future_idx
        forecast_monthly[p][(2026, cal_month)] = round(dampened_slope * series_pos + new_intercept, 1)

# ── Build chart data ───────────────────────────────────────────────────────
# Labels = all actual months + a divider at Jan 2026
forecast_keys = [(2026, m) for m in range(1, 7)]
forecast_labels = [f"{datetime.date(2026,m,1).strftime('%b %Y')}" for _,m in forecast_keys]

# We'll show all months on one x-axis, highlighting the forecast window
chart_labels = all_month_labels  # 2023-01 to 2026-06

# Find index where 2026-01 starts
jan2026_idx = next(i for i,(y,m) in enumerate(all_month_keys) if y==2026 and m==1)

charts_html = ""
scripts = ""

for i, p in enumerate(products):
    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)
    chart_id = f"chart_{i}"

    # Full actual data for this product across all months
    actual_full  = [round(avg(monthly_actual[p].get(k,[])), 1) for k in all_month_keys]

    # Forecast line: None for historical months, then forecast values for Jan-Jun 2026
    forecast_full = []
    for idx, k in enumerate(all_month_keys):
        if k == (2025, 12):
            # Bridge point — connect to forecast from Dec 2025 actual
            forecast_full.append(actual_full[idx])
        elif k in forecast_monthly[p]:
            forecast_full.append(forecast_monthly[p][k])
        else:
            forecast_full.append(None)

    # Error bars: difference between forecast and actual for 2026 months
    errors = []
    for k in all_month_keys:
        if k in forecast_monthly[p] and k in monthly_actual[p]:
            actual_val   = round(avg(monthly_actual[p][k]), 1)
            forecast_val = forecast_monthly[p][k]
            errors.append(round(forecast_val - actual_val, 1))
        else:
            errors.append(None)

    # Compute MAPE for 2026 Jan-Jun
    mape_vals = []
    for k in forecast_keys:
        if k in monthly_actual[p] and monthly_actual[p][k]:
            actual_v   = avg(monthly_actual[p][k])
            forecast_v = forecast_monthly[p][k]
            mape_vals.append(abs(forecast_v - actual_v) / actual_v * 100)
    mape = avg(mape_vals)

    # Error direction summary
    overestimates = sum(1 for e in errors if e and e > 0)
    underestimates = sum(1 for e in errors if e and e < 0)
    bias = "overestimated" if overestimates > underestimates else "underestimated"

    charts_html += f"""
    <div class="chart-box">
        <h3>{p}</h3>
        <div class="error-badge">
            Avg Forecast Error (MAPE): <strong>{mape:.1f}%</strong>
            &nbsp;|&nbsp; Forecast generally <strong>{bias}</strong> actual demand
        </div>
        <canvas id="{chart_id}" height="100"></canvas>
    </div>
    """

    scripts += f"""
    (function() {{
        var ctx = document.getElementById('{chart_id}').getContext('2d');
        // Draw shaded forecast region
        var forecastStartIdx = {jan2026_idx - 1};
        var shadingPlugin = {{
            id: 'forecastShading_{i}',
            beforeDraw(chart) {{
                var ctx = chart.ctx;
                var xScale = chart.scales.x;
                var yScale = chart.scales.y;
                var startX = xScale.getPixelForValue(forecastStartIdx);
                var endX   = xScale.getPixelForValue(xScale.max);
                ctx.save();
                ctx.fillStyle = 'rgba(200,220,255,0.18)';
                ctx.fillRect(startX, yScale.top, endX - startX, yScale.bottom - yScale.top);
                ctx.restore();
            }}
        }};

        new Chart(ctx, {{
            plugins: [shadingPlugin],
            type: 'line',
            data: {{
                labels: {json.dumps(chart_labels)},
                datasets: [
                    {{
                        label: 'Actual Sales',
                        data: {json.dumps(actual_full)},
                        borderColor: '{colors[i]}',
                        backgroundColor: '{colors[i]}',
                        borderWidth: 2.5,
                        fill: false,
                        tension: 0.3,
                        pointRadius: 3,
                        order: 1
                    }},
                    {{
                        label: 'Our Forecast (Jan–Jun 2026)',
                        data: {json.dumps(forecast_full)},
                        borderColor: '#7f8c8d',
                        backgroundColor: 'rgba(127,140,141,0.1)',
                        borderWidth: 2.5,
                        borderDash: [8, 4],
                        fill: false,
                        tension: 0.3,
                        pointRadius: 4,
                        pointStyle: 'triangle',
                        order: 2
                    }},
                    {{
                        label: 'Forecast Error (+over / -under)',
                        data: {json.dumps(errors)},
                        borderColor: 'rgba(155,89,182,0.6)',
                        backgroundColor: 'rgba(155,89,182,0.15)',
                        borderWidth: 1.5,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 3,
                        borderDash: [3, 3],
                        order: 3,
                        yAxisID: 'yError'
                    }}
                ]
            }},
            options: {{
                responsive: true,
                animation: false,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{ display: true, position: 'top' }},
                    tooltip: {{
                        callbacks: {{
                            label: function(ctx) {{
                                if (ctx.parsed.y === null) return null;
                                return ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + (ctx.dataset.yAxisID === 'yError' ? ' units error' : ' units/day');
                            }}
                        }}
                    }}
                }},
                scales: {{
                    x: {{
                        ticks: {{ maxTicksLimit: 20, maxRotation: 45 }},
                        title: {{ display: true, text: 'Month' }}
                    }},
                    y: {{
                        position: 'left',
                        title: {{ display: true, text: 'Avg Daily Units Sold' }}
                    }},
                    yError: {{
                        position: 'right',
                        title: {{ display: true, text: 'Forecast Error (units/day)' }},
                        grid: {{ drawOnChartArea: false }},
                        ticks: {{ color: '#9b59b6' }}
                    }}
                }}
            }}
        }});
    }})();
    """

html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Forecast Accuracy: Predicted vs Actual 2026</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; margin-bottom:4px; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:20px; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:88%; margin:0 auto 40px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; }}
        .insight {{ background:#eaf3fb; border-left:4px solid #2980b9; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a3a4a; line-height:1.7; width:85%; margin:0 auto 24px auto; }}
        .error-badge {{ background:#f0f0f0; border-radius:20px; padding:6px 16px; font-size:.85rem; text-align:center; margin-bottom:14px; display:inline-block; width:auto; }}
        .chart-box > .error-badge {{ display:block; margin:0 auto 14px auto; width:fit-content; }}
        .timeline-note {{ text-align:center; font-size:.82rem; color:#888; margin-bottom:20px; }}
    </style>
</head>
<body>
    <h1>Forecast Accuracy: Our Prediction vs What Actually Happened</h1>
    <p class="subtitle">
        <span style="color:#555;">■</span> Full dataset: Jan 2023 – Jun 2026 &nbsp;|&nbsp;
        <span style="background:rgba(200,220,255,0.5); padding:2px 8px; border-radius:4px;">Shaded region = Forecast window (Jan–Jun 2026)</span>
    </p>

    <div class="insight">
        📐 <strong>How to read these charts:</strong>
        Each chart shows the <strong>full 3.5-year actual sales history</strong> (solid colored line) alongside our
        <strong>corrected forecast</strong> for Jan–Jun 2026 (grey dashed line). The <strong>purple error band</strong>
        (right axis) shows the per-month error — positive means we overestimated, negative means we underestimated.
        The closer the dashed line tracks the solid line in the shaded region, the better the forecast was.
    </div>

    <p class="timeline-note">← Historical (2023–2025) | <strong>Forecast Zone</strong> (Jan–Jun 2026) →</p>

    {charts_html}

    <script>{scripts}</script>
</body>
</html>"""

with open('forecast_accuracy.html', 'w') as f:
    f.write(html_content)

print("Done! Generated forecast_accuracy.html")
