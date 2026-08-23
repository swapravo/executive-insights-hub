import csv
from collections import defaultdict
import json
import datetime
import statistics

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
months_labels = ['Jan 2025', 'Feb 2025', 'Mar 2025', 'Apr 2025', 'May 2025', 'Jun 2025', 'Jul 2025', 'Aug 2025', 'Sep 2025', 'Oct 2025', 'Nov 2025', 'Dec 2025', 'Jan 2026 (Est)', 'Feb 2026 (Est)', 'Mar 2026 (Est)']
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']

charts_html = ""
scripts = ""

for i, p in enumerate(products):
    # Historical Data
    hist_data = [avg(monthly_by_product[p].get(m, [])) for m in range(1, 13)]
    
    # Calculate Standard Deviation for variance
    all_daily_sales = []
    for m in range(1, 13):
        all_daily_sales.extend(monthly_by_product[p].get(m, []))
    stdev = statistics.stdev(all_daily_sales)
    
    # Linear Regression for trend
    n = 12
    x = list(range(1, 13))
    y = hist_data
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi**2 for xi in x)
    
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x**2)
    intercept = (sum_y - slope * sum_x) / n
    
    # Forecast Data
    forecast_data = [None] * 11 + [hist_data[-1]] # Connect from Dec
    upper_bound = [None] * 11 + [hist_data[-1] + stdev]
    lower_bound = [None] * 11 + [hist_data[-1] - stdev]
    
    for m in range(13, 16):
        val = slope * m + intercept
        forecast_data.append(val)
        upper_bound.append(val + stdev) 
        lower_bound.append(val - stdev) 
        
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
                labels: {json.dumps(months_labels)},
                datasets: [
                    {{
                        label: 'Expected Highs (Promo/Weekend)',
                        data: {json.dumps(upper_bound)},
                        borderColor: 'rgba(0,0,0,0)',
                        backgroundColor: 'rgba({r},{g},{b},0.15)',
                        fill: '+1',
                        pointRadius: 0,
                        borderWidth: 0,
                        order: 4
                    }},
                    {{
                        label: 'Expected Lows (No Promo/Weekday)',
                        data: {json.dumps(lower_bound)},
                        borderColor: 'rgba(0,0,0,0)',
                        backgroundColor: 'rgba(0,0,0,0)',
                        fill: false,
                        pointRadius: 0,
                        borderWidth: 0,
                        order: 5
                    }},
                    {{
                        label: 'Actual Averages (2025)',
                        data: {json.dumps(hist_data + [None]*3)},
                        borderColor: '{colors[i]}',
                        backgroundColor: '{colors[i]}',
                        borderWidth: 3,
                        fill: false,
                        tension: 0.1,
                        order: 2
                    }},
                    {{
                        label: 'Forecast Trend (2026)',
                        data: {json.dumps(forecast_data)},
                        borderColor: '{colors[i]}',
                        borderWidth: 3,
                        borderDash: [5, 5],
                        fill: false,
                        tension: 0,
                        order: 1
                    }}
                ]
            }},
            options: {{
                responsive: true,
                interaction: {{ mode: 'index', intersect: false }},
                plugins: {{
                    legend: {{ 
                        display: true, 
                        position: 'top',
                        labels: {{
                            filter: function(item) {{
                                return !item.text.includes('Highs') && !item.text.includes('Lows');
                            }}
                        }}
                    }},
                    tooltip: {{
                        callbacks: {{
                            label: function(context) {{
                                let label = context.dataset.label || '';
                                if (label) label += ': ';
                                if (context.parsed.y !== null) {{
                                    label += Math.round(context.parsed.y) + ' units/day';
                                }}
                                return label;
                            }}
                        }}
                    }}
                }},
                scales: {{
                    y: {{ title: {{ display: true, text: 'Average Daily Units Sold' }} }}
                }}
            }}
        }});
    }})();
    """

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>2026 Demand Forecast (Separated)</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; background:#f8f9fa; color:#333; }}
        h2 {{ text-align: center; color: #2c3e50; }}
        .chart-box {{ background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 85%; margin: 0 auto 40px auto; }}
        h3 {{ text-align: center; color: #2c3e50; margin-top: 0; }}
        .explanation {{ width: 85%; margin: 20px auto; background: #eaf3fb; border-left: 4px solid #2980b9; padding: 15px; border-radius: 4px; line-height: 1.6; }}
    </style>
</head>
<body>
    <h2>2026 Forecast: Expected Averages, Highs, and Lows</h2>
    
    <div class="explanation">
        <strong>How to read these charts:</strong><br>
        - <strong>Solid Line:</strong> Your actual monthly averages throughout 2025.<br>
        - <strong>Dashed Line:</strong> The mathematical trend (Linear Regression) projecting the average for Q1 2026.<br>
        - <strong>Shaded Band:</strong> The expected variance (Standard Deviation). Your sales will spike to the <strong>top</strong> of the band on promotion weekends, and drop to the <strong>bottom</strong> of the band on quiet weekdays.
    </div>
    
    {charts_html}

    <script>
        {scripts}
    </script>
</body>
</html>
"""

with open('forecast_2026.html', 'w') as f:
    f.write(html_content)

print("HTML plot updated as forecast_2026.html")
