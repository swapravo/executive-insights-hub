import csv
from collections import defaultdict
import json
import statistics
import math

# Aggregate daily sales per product (summed across all locations)
sales = defaultdict(lambda: defaultdict(float))
dates = set()

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        date = row['Date']
        product = row['Product']
        units = float(row['Units Sold'])
        sales[product][date] += units
        dates.add(date)

sorted_dates = sorted(list(dates))

charts_html = ""
scripts = ""
border_colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']
bg_colors = ['rgba(231,76,60,0.15)', 'rgba(41,128,185,0.15)', 'rgba(243,156,18,0.15)', 'rgba(39,174,96,0.15)']
product_names = list(sales.keys())

for i, product in enumerate(product_names):
    date_sales = sales[product]
    data = [date_sales.get(date, 0) for date in sorted_dates]
    
    mean_val = statistics.mean(data)
    median_val = statistics.median(data)
    std_val = statistics.stdev(data)
    
    upper1 = mean_val + std_val
    lower1 = mean_val - std_val
    upper2 = mean_val + 2*std_val
    lower2 = mean_val - 2*std_val
    
    upper1_data = [upper1] * len(sorted_dates)
    lower1_data = [lower1] * len(sorted_dates)
    upper2_data = [upper2] * len(sorted_dates)
    lower2_data = [lower2] * len(sorted_dates)
    mean_data   = [mean_val] * len(sorted_dates)
    median_data = [median_val] * len(sorted_dates)
    
    chart_id = f"chart_{i}"
    charts_html += f"""
    <div class="chart-container">
        <h3>{product}</h3>
        <div class="legend-box">
            <span class="legend-item"><span class="line solid" style="background:{border_colors[i]};"></span> Daily Sales</span>
            <span class="legend-item"><span class="line dashed-dark"></span> Mean ({mean_val:.0f})</span>
            <span class="legend-item"><span class="line dashed-gray"></span> Median ({median_val:.0f})</span>
            <span class="legend-item"><span class="band band1"></span> ±1 SD ({lower1:.0f}–{upper1:.0f})</span>
            <span class="legend-item"><span class="band band2"></span> ±2 SD ({lower2:.0f}–{upper2:.0f})</span>
        </div>
        <div class="annotation-box">
            <strong>Standard Deviation: {std_val:.1f} units</strong><br>
            On a typical day, sales are within <strong>±{std_val:.0f}</strong> units of the mean ({mean_val:.0f}).<br>
            &nbsp;&nbsp;→ <strong>68%</strong> of days fall in the <span style="background:#555;color:#fff;padding:1px 5px;border-radius:3px;">dark band</span> ({lower1:.0f}–{upper1:.0f} units)<br>
            &nbsp;&nbsp;→ <strong>95%</strong> of days fall in the <span style="background:#aaa;color:#fff;padding:1px 5px;border-radius:3px;">light band</span> ({lower2:.0f}–{upper2:.0f} units)<br>
            &nbsp;&nbsp;→ Mean is <strong>{abs(mean_val - median_val):.1f}</strong> units {'above' if mean_val > median_val else 'below'} Median → the distribution is <strong>right-skewed</strong> (occasional high-sales spikes pull the average up).
        </div>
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
                        label: '+2 SD ceiling',
                        data: {json.dumps(upper2_data)},
                        borderColor: 'rgba(180,180,180,0)',
                        backgroundColor: 'rgba(200,200,200,0.15)',
                        fill: '+1',
                        pointRadius: 0,
                        order: 5
                    }},
                    {{
                        label: '+1 SD ceiling',
                        data: {json.dumps(upper1_data)},
                        borderColor: 'rgba(100,100,100,0)',
                        backgroundColor: 'rgba(100,100,100,0.25)',
                        fill: '+1',
                        pointRadius: 0,
                        order: 4
                    }},
                    {{
                        label: 'Mean',
                        data: {json.dumps(mean_data)},
                        borderColor: '#1a1a1a',
                        borderWidth: 2,
                        borderDash: [8, 4],
                        fill: false,
                        pointRadius: 0,
                        order: 3
                    }},
                    {{
                        label: '-1 SD floor',
                        data: {json.dumps(lower1_data)},
                        borderColor: 'rgba(100,100,100,0)',
                        backgroundColor: 'rgba(200,200,200,0.15)',
                        fill: '+1',
                        pointRadius: 0,
                        order: 5
                    }},
                    {{
                        label: '-2 SD floor',
                        data: {json.dumps(lower2_data)},
                        borderColor: 'rgba(180,180,180,0)',
                        backgroundColor: 'rgba(200,200,200,0)',
                        fill: false,
                        pointRadius: 0,
                        order: 6
                    }},
                    {{
                        label: 'Median',
                        data: {json.dumps(median_data)},
                        borderColor: '#8e44ad',
                        borderWidth: 2,
                        borderDash: [4, 4],
                        fill: false,
                        pointRadius: 0,
                        order: 2
                    }},
                    {{
                        label: 'Daily Sales',
                        data: {json.dumps(data)},
                        borderColor: '{border_colors[i]}',
                        borderWidth: 1.5,
                        fill: false,
                        tension: 0.2,
                        pointRadius: 0,
                        order: 1
                    }}
                ]
            }},
            options: {{
                responsive: true,
                animation: false,
                interaction: {{
                    mode: 'index',
                    intersect: false,
                }},
                plugins: {{
                    legend: {{ display: false }},
                    tooltip: {{
                        callbacks: {{
                            label: function(ctx) {{
                                if (['Daily Sales','Mean','Median'].includes(ctx.dataset.label)) {{
                                    return ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(0) + ' units';
                                }}
                                return null;
                            }}
                        }},
                        filter: function(item) {{
                            return ['Daily Sales','Mean','Median'].includes(item.dataset.label);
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
                        title: {{ display: true, text: 'Total Units Sold (All Locations)' }}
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
    <title>Sales – Standard Deviation Visualised</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background:#f8f9fa; padding: 24px; color:#222; }}
        h1 {{ text-align:center; font-size:1.5rem; margin-bottom:6px; }}
        .subtitle {{ text-align:center; color:#555; font-size:0.95rem; margin-bottom:30px; }}
        .chart-container {{ background:#fff; border-radius:10px; box-shadow:0 2px 8px rgba(0,0,0,0.08); width: 85%; margin: 30px auto; padding: 24px; }}
        h3 {{ text-align:center; margin-top:0; font-size:1.2rem; }}
        .legend-box {{ display:flex; flex-wrap:wrap; gap:14px; justify-content:center; margin-bottom:12px; font-size:0.85rem; }}
        .legend-item {{ display:flex; align-items:center; gap:6px; }}
        .line {{ display:inline-block; width:28px; height:3px; border-radius:2px; }}
        .solid {{ }}
        .dashed-dark {{ background: repeating-linear-gradient(to right, #1a1a1a 0, #1a1a1a 8px, transparent 8px, transparent 12px); height:2px; }}
        .dashed-gray  {{ background: repeating-linear-gradient(to right, #8e44ad 0, #8e44ad 4px, transparent 4px, transparent 8px); height:2px; }}
        .band {{ display:inline-block; width:28px; height:14px; border-radius:3px; }}
        .band1 {{ background:rgba(100,100,100,0.35); }}
        .band2 {{ background:rgba(200,200,200,0.45); }}
        .annotation-box {{ background:#f0f4ff; border-left:4px solid #2c3e50; border-radius:4px; padding:12px 16px; margin-bottom:16px; font-size:0.88rem; line-height:1.7; }}
    </style>
</head>
<body>
    <h1>Daily Sales per Product — Standard Deviation Visualised</h1>
    <p class="subtitle">
        Shaded bands show <strong>±1 SD</strong> (68% of days) and <strong>±2 SD</strong> (95% of days) from the mean.<br>
        The gap between mean (black dashed) and median (purple dashed) reveals skew.
    </p>
    {charts_html}
    <script>
        {scripts}
    </script>
</body>
</html>
"""

with open('sales_plots_sd.html', 'w') as f:
    f.write(html_content)

print("Done! Generated sales_plots_sd.html")
