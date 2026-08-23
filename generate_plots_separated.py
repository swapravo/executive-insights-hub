import csv
from collections import defaultdict
import json
import statistics

# Aggregate sales by date and product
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

colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0']
product_names = list(sales.keys())

for i, product in enumerate(product_names):
    date_sales = sales[product]
    data = [date_sales.get(date, 0) for date in sorted_dates]
    mean_val = statistics.mean(data)
    mean_data = [mean_val for _ in sorted_dates]
    
    chart_id = f"chart_{i}"
    charts_html += f"""
    <div class="chart-container">
        <h3>{product}</h3>
        <canvas id="{chart_id}"></canvas>
    </div>
    """
    
    scripts += f"""
    new Chart(document.getElementById('{chart_id}').getContext('2d'), {{
        type: 'line',
        data: {{
            labels: {json.dumps(sorted_dates)},
            datasets: [
                {{
                    label: 'Daily Sales',
                    data: {json.dumps(data)},
                    borderColor: '{colors[i % len(colors)]}',
                    backgroundColor: '{colors[i % len(colors)]}',
                    fill: false,
                    tension: 0.1
                }},
                {{
                    label: 'Mean Sales ({mean_val:.2f})',
                    data: {json.dumps(mean_data)},
                    borderColor: '#333333',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0
                }}
            ]
        }},
        options: {{
            responsive: true,
            interaction: {{
                mode: 'index',
                intersect: false,
            }},
            scales: {{
                x: {{ display: true, title: {{ display: true, text: 'Date' }} }},
                y: {{ display: true, title: {{ display: true, text: 'Total Units Sold (All Locations)' }} }}
            }}
        }}
    }});
    """

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Sales Over Time</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; }}
        .chart-container {{ width: 80%; margin: 40px auto; padding-bottom: 40px; border-bottom: 1px solid #eee; }}
        .chart-container:last-child {{ border-bottom: none; }}
        h2, h3 {{ text-align: center; color: #333; }}
    </style>
</head>
<body>
    <h2>Daily Total Sales and Average per Product</h2>
    {charts_html}
    <script>
        {scripts}
    </script>
</body>
</html>
"""

with open('sales_plots_separated.html', 'w') as f:
    f.write(html_content)

print("HTML plot generated as sales_plots_separated.html")
