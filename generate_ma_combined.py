import csv
from collections import defaultdict
import json
import datetime

# Aggregate daily units sold per product across all locations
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

# Build datasets for combined chart (30-day MA only for all products)
combined_datasets = []
for i, p in enumerate(products):
    raw = [daily_sales[p].get(d, 0) for d in sorted_dates]
    ma30 = moving_average(raw, 30)
    r, g, b = int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)

    # Raw (faded)
    combined_datasets.append({
        'label': f'{p} (Raw)',
        'data': raw,
        'borderColor': f'rgba({r},{g},{b},0.15)',
        'borderWidth': 1,
        'fill': False,
        'pointRadius': 0,
        'tension': 0.1,
        'order': 2
    })
    # 30-day MA
    combined_datasets.append({
        'label': f'{p} — 30-Day MA',
        'data': ma30,
        'borderColor': colors[i],
        'borderWidth': 2.5,
        'fill': False,
        'pointRadius': 0,
        'tension': 0.4,
        'order': 1
    })

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>30-Day Moving Average Demand</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f8f9fa; padding: 24px; color: #222; }}
        h1 {{ text-align: center; font-size: 1.6rem; margin-bottom: 6px; color: #2c3e50; }}
        .subtitle {{ text-align: center; color: #666; font-size: 0.95rem; margin-bottom: 30px; }}
        .chart-box {{
            background: #fff; border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.09);
            width: 90%; margin: 0 auto 40px auto; padding: 28px;
        }}
        .insight {{
            background: #eaf3fb; border-left: 4px solid #2980b9; border-radius: 4px;
            padding: 12px 18px; font-size: 0.88rem; color: #1a3a4a; line-height: 1.7;
            width: 88%; margin: 0 auto 30px auto;
        }}
        .legend-row {{
            display: flex; flex-wrap: wrap; gap: 16px; justify-content: center;
            width: 90%; margin: 0 auto 24px auto; font-size: 0.88rem;
        }}
        .leg {{ display: flex; align-items: center; gap: 8px; }}
        .dot {{ width: 14px; height: 14px; border-radius: 50%; display: inline-block; }}
        .faded {{ opacity: 0.25; }}
    </style>
</head>
<body>
    <h1>Demand Trend — 30-Day Moving Average</h1>
    <p class="subtitle">Faded lines = raw daily sales &nbsp;|&nbsp; Solid bold lines = smoothed 30-day moving average (true demand trend)</p>

    <div class="insight">
        💡 <strong>What a 30-Day Moving Average tells you:</strong>
        On any given day, the moving average shows the average demand over the <em>past 30 days</em>.
        This completely removes weekly and promotional noise, leaving only the underlying long-term demand signal.
        A <strong>rising MA</strong> = the product is genuinely gaining traction. A <strong>flat or falling MA</strong> = demand has plateaued or is softening.
    </div>

    <div class="legend-row">
        {"".join([f'<div class="leg"><span class="dot" style="background:{colors[i]};"></span><strong>{p}</strong></div>' for i, p in enumerate(products)])}
    </div>

    <div class="chart-box">
        <canvas id="combinedChart"></canvas>
    </div>

    <script>
        new Chart(document.getElementById('combinedChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(sorted_dates)},
                datasets: {json.dumps(combined_datasets)}
            }},
            options: {{
                responsive: true,
                animation: false,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{
                        display: true,
                        position: 'bottom',
                        labels: {{
                            filter: function(item) {{
                                // Only show MA lines in legend, not raw
                                return item.text.includes('30-Day');
                            }},
                            usePointStyle: true
                        }}
                    }},
                    tooltip: {{
                        filter: function(item) {{
                            return item.dataset.label.includes('30-Day');
                        }},
                        callbacks: {{
                            label: function(ctx) {{
                                if (ctx.parsed.y === null) return null;
                                return ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + ' units';
                            }}
                        }}
                    }}
                }},
                scales: {{
                    x: {{
                        display: true,
                        ticks: {{ maxTicksLimit: 12, maxRotation: 45 }},
                        title: {{ display: true, text: 'Date' }}
                    }},
                    y: {{
                        display: true,
                        title: {{ display: true, text: 'Units Sold (All Locations)' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""

with open('moving_average_demand.html', 'w') as f:
    f.write(html_content)

print("Done! Updated moving_average_demand.html")
