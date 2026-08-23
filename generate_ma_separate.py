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

charts_html = ""
scripts = ""

for i, p in enumerate(products):
    raw = [daily_sales[p].get(d, 0) for d in sorted_dates]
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
                        borderColor: 'rgba({r},{g},{b},0.18)',
                        borderWidth: 1,
                        fill: false,
                        pointRadius: 0,
                        tension: 0.1,
                        order: 2
                    }},
                    {{
                        label: '30-Day Moving Average',
                        data: {json.dumps(ma30)},
                        borderColor: '{colors[i]}',
                        borderWidth: 2.5,
                        fill: false,
                        pointRadius: 0,
                        tension: 0.4,
                        order: 1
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
                        filter: function(item) {{
                            return item.dataset.label.includes('Moving');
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
    }})();
    """

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>30-Day Moving Average Demand per Product</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f8f9fa; padding: 24px; color: #222; }}
        h1 {{ text-align: center; font-size: 1.6rem; margin-bottom: 6px; color: #2c3e50; }}
        .subtitle {{ text-align: center; color: #666; font-size: 0.95rem; margin-bottom: 10px; }}
        .insight {{
            background: #eaf3fb; border-left: 4px solid #2980b9; border-radius: 4px;
            padding: 12px 18px; font-size: 0.88rem; color: #1a3a4a; line-height: 1.7;
            width: 83%; margin: 0 auto 30px auto;
        }}
        .chart-box {{
            background: #fff; border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.09);
            width: 85%; margin: 0 auto 40px auto; padding: 24px;
        }}
        h3 {{ text-align: center; margin-top: 0; color: #2c3e50; }}
    </style>
</head>
<body>
    <h1>Demand Trend — 30-Day Moving Average</h1>
    <p class="subtitle">One chart per product &nbsp;|&nbsp; Faded = raw daily sales &nbsp;|&nbsp; Bold = 30-day smoothed trend</p>

    <div class="insight">
        💡 <strong>How to read:</strong> The faded line shows raw daily sales (noisy).
        The bold colored line is the 30-day moving average — it averages the last 30 days at every point,
        filtering out weekly cycles and one-off spikes to reveal the true long-term demand trend.
        A <strong>rising line</strong> = growing demand. A <strong>flat line</strong> = stable demand. A <strong>falling line</strong> = softening demand.
    </div>

    {charts_html}

    <script>
        {scripts}
    </script>
</body>
</html>
"""

with open('moving_average_demand.html', 'w') as f:
    f.write(html_content)

print("Done! Updated moving_average_demand.html")
