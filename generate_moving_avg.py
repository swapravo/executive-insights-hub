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
            result.append(None)  # not enough data yet
        else:
            window_data = data[i - window + 1 : i + 1]
            result.append(sum(window_data) / window)
    return result

charts_html = ""
scripts = ""

for i, p in enumerate(products):
    raw_data = [daily_sales[p].get(d, 0) for d in sorted_dates]
    ma7  = moving_average(raw_data, 7)
    ma30 = moving_average(raw_data, 30)

    chart_id = f"chart_{i}"
    first_date = sorted_dates[0]
    last_date = sorted_dates[-1]

    charts_html += f"""
    <div class="chart-container">
        <h3>{p}</h3>
        <canvas id="{chart_id}"></canvas>
    </div>
    """

    scripts += f"""
    (function() {{
        var ctx = document.getElementById('{chart_id}').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {json.dumps(sorted_dates)},
                datasets: [
                    {{
                        label: 'Daily Sales (Raw)',
                        data: {json.dumps(raw_data)},
                        borderColor: 'rgba({",".join([str(x) for x in [int(colors[i][1:3],16), int(colors[i][3:5],16), int(colors[i][5:7],16)]])}, 0.25)',
                        borderWidth: 1,
                        fill: false,
                        pointRadius: 0,
                        tension: 0.1,
                        order: 3
                    }},
                    {{
                        label: '7-Day Moving Avg (Weekly Trend)',
                        data: {json.dumps(ma7)},
                        borderColor: '{colors[i]}',
                        borderWidth: 2,
                        fill: false,
                        pointRadius: 0,
                        tension: 0.4,
                        order: 2
                    }},
                    {{
                        label: '30-Day Moving Avg (Monthly Trend)',
                        data: {json.dumps(ma30)},
                        borderColor: '#2c3e50',
                        borderWidth: 2.5,
                        borderDash: [8, 4],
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
                            return item.parsed.y !== null;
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
    <title>Moving Average Demand Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f8f9fa; padding: 24px; color: #222; }}
        h1 {{ text-align: center; font-size: 1.6rem; margin-bottom: 6px; color: #2c3e50; }}
        .subtitle {{ text-align: center; color: #555; font-size: 0.95rem; margin-bottom: 10px; }}
        .legend-guide {{
            background: #fff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            width: 80%; margin: 0 auto 30px auto; padding: 16px 24px;
            display: flex; flex-wrap: wrap; gap: 20px; justify-content: center; font-size: 0.9rem;
        }}
        .legend-item {{ display: flex; align-items: center; gap: 10px; }}
        .line {{ display: inline-block; height: 3px; width: 36px; border-radius: 2px; }}
        .chart-container {{
            background: #fff; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            width: 85%; margin: 0 auto 36px auto; padding: 24px;
        }}
        h3 {{ text-align: center; margin-top: 0; font-size: 1.2rem; color: #2c3e50; }}
        .insight {{
            background: #eaf3fb; border-left: 4px solid #2980b9; border-radius: 4px;
            padding: 10px 16px; font-size: 0.85rem; color: #1a3a4a; line-height: 1.6;
            margin-bottom: 16px;
        }}
    </style>
</head>
<body>
    <h1>Moving Average Demand Analysis</h1>
    <p class="subtitle">Smoothing out daily noise to reveal the true underlying demand trend for each product.</p>
    
    <div class="legend-guide">
        <div class="legend-item">
            <span class="line" style="background: rgba(150,150,150,0.4);"></span>
            <span><strong>Faded line:</strong> Raw daily sales — noisy, hard to interpret</span>
        </div>
        <div class="legend-item">
            <span class="line" style="background: #e74c3c;"></span>
            <span><strong>Solid colored line:</strong> 7-Day MA — smooths weekly cycles (captures short-term trends)</span>
        </div>
        <div class="legend-item">
            <span class="line" style="background: #2c3e50; border-top: 3px dashed #2c3e50; height:0;"></span>
            <span><strong>Dark dashed line:</strong> 30-Day MA — reveals the long-term growth trajectory</span>
        </div>
    </div>

    <div class="insight">
        💡 <strong>How to read this:</strong> When the 7-Day MA (solid) is <em>above</em> the 30-Day MA (dashed), demand is in a short-term upswing. When it dips <em>below</em>, a dip is underway. If the 30-Day MA is consistently rising, the product has long-term growing demand.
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

print("Done! Generated moving_average_demand.html")
