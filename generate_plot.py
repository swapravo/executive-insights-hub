import csv
from collections import defaultdict
import json

# Aggregate sales by date and product
sales = defaultdict(lambda: defaultdict(int))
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

datasets = []
colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0']
color_idx = 0

for product, date_sales in sales.items():
    data = [date_sales.get(date, 0) for date in sorted_dates]
    datasets.append({
        'label': product,
        'data': data,
        'borderColor': colors[color_idx % len(colors)],
        'fill': False,
        'tension': 0.1
    })
    color_idx += 1

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Sales Over Time</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{ font-family: sans-serif; padding: 20px; }}
        .chart-container {{ width: 90%; margin: auto; }}
    </style>
</head>
<body>
    <h2>Daily Sales (Units Sold) per Product</h2>
    <div class="chart-container">
        <canvas id="salesChart"></canvas>
    </div>
    <script>
        const ctx = document.getElementById('salesChart').getContext('2d');
        const salesChart = new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {json.dumps(sorted_dates)},
                datasets: {json.dumps(datasets)}
            }},
            options: {{
                responsive: true,
                interaction: {{
                    mode: 'index',
                    intersect: false,
                }},
                plugins: {{
                    title: {{
                        display: true,
                        text: 'Total Units Sold Across All Locations'
                    }},
                    tooltip: {{
                        mode: 'index',
                        intersect: false
                    }}
                }},
                scales: {{
                    x: {{
                        display: true,
                        title: {{
                            display: true,
                            text: 'Date'
                        }}
                    }},
                    y: {{
                        display: true,
                        title: {{
                            display: true,
                            text: 'Units Sold'
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""

with open('sales_plot.html', 'w') as f:
    f.write(html_content)

print("HTML plot generated as sales_plot.html")
