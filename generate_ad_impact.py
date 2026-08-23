import csv
from collections import defaultdict
import json
import statistics

# Read first to find median ad spend per product
ad_spends = defaultdict(list)
sales_data = defaultdict(list)

with open('freshbite_foods_demand_forecasting_2025.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        p = row['Product']
        ad = float(row['Ad Spend'])
        units = float(row['Units Sold'])
        ad_spends[p].append(ad)
        sales_data[p].append({'ad': ad, 'units': units})

median_ad_spend = {p: statistics.median(spends) for p, spends in ad_spends.items()}

# Aggregate high vs low ad spend
high_ad_avg = {}
low_ad_avg = {}

for p, data in sales_data.items():
    high_units = [d['units'] for d in data if d['ad'] > median_ad_spend[p]]
    low_units = [d['units'] for d in data if d['ad'] <= median_ad_spend[p]]
    
    high_ad_avg[p] = statistics.mean(high_units) if high_units else 0
    low_ad_avg[p] = statistics.mean(low_units) if low_units else 0

products = list(high_ad_avg.keys())
high_ad_data = [high_ad_avg[p] for p in products]
low_ad_data = [low_ad_avg[p] for p in products]

# Prepare scatter plot data (taking a sample if too large, or just plot all)
scatter_datasets = []
colors = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']
for i, p in enumerate(products):
    scatter_data = [{'x': d['ad'], 'y': d['units']} for d in sales_data[p]]
    scatter_datasets.append({
        'label': p,
        'data': scatter_data,
        'backgroundColor': colors[i % len(colors)],
        'pointRadius': 3,
        'pointHoverRadius': 5
    })

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Impact of Ad Spend on Sales</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; background:#f8f9fa; color:#333; }}
        h2 {{ text-align: center; }}
        .container {{ display: flex; flex-direction: column; align-items: center; gap: 40px; margin-top: 20px; }}
        .chart-box {{ background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 80%; }}
        .explanation {{ width: 80%; margin: 0 auto; line-height: 1.6; font-size: 1.1em; }}
    </style>
</head>
<body>
    <h2>How Ad Spend Affects Sales</h2>
    
    <div class="explanation">
        <p>To understand the impact of advertising, we split the days into two categories for each product:</p>
        <ul>
            <li><strong>High Ad Spend:</strong> Days where the ad budget was above the product's median.</li>
            <li><strong>Low/Normal Ad Spend:</strong> Days where the ad budget was below or equal to the median.</li>
        </ul>
    </div>

    <div class="container">
        <!-- Bar Chart -->
        <div class="chart-box">
            <h3 style="text-align:center;">Average Daily Units Sold (High vs. Low Ad Spend)</h3>
            <canvas id="barChart"></canvas>
        </div>

        <!-- Scatter Plot -->
        <div class="chart-box">
            <h3 style="text-align:center;">Direct Correlation: Ad Spend vs. Units Sold</h3>
            <canvas id="scatterChart"></canvas>
        </div>
    </div>

    <script>
        // Bar Chart
        new Chart(document.getElementById('barChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(products)},
                datasets: [
                    {{
                        label: 'High Ad Spend Days',
                        data: {json.dumps(high_ad_data)},
                        backgroundColor: '#2ecc71'
                    }},
                    {{
                        label: 'Low Ad Spend Days',
                        data: {json.dumps(low_ad_data)},
                        backgroundColor: '#95a5a6'
                    }}
                ]
            }},
            options: {{
                responsive: true,
                scales: {{
                    y: {{ beginAtZero: true, title: {{ display: true, text: 'Average Units Sold' }} }}
                }}
            }}
        }});

        // Scatter Plot
        new Chart(document.getElementById('scatterChart'), {{
            type: 'scatter',
            data: {{
                datasets: {json.dumps(scatter_datasets)}
            }},
            options: {{
                responsive: true,
                scales: {{
                    x: {{ title: {{ display: true, text: 'Ad Spend ($)' }} }},
                    y: {{ title: {{ display: true, text: 'Units Sold' }} }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""

with open('ad_spend_impact.html', 'w') as f:
    f.write(html_content)

print("HTML plot generated as ad_spend_impact.html")
