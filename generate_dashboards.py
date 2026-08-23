import csv, json, datetime
from collections import defaultdict

# ── Load data ──────────────────────────────────────────────────────────────
rows = []
with open('freshbite_foods_demand_forecasting_2023_2026_H1_updated.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

def avg(lst): return sum(lst)/len(lst) if lst else 0
def flt(v):   return float(v) if v else 0.0

products = ['Chips 100g', 'Butter Biscuits 200g', 'Instant Noodles Pack', 'Mango Juice 1L']
colors   = {'Chips 100g':'#e74c3c','Butter Biscuits 200g':'#2980b9',
            'Instant Noodles Pack':'#f39c12','Mango Juice 1L':'#27ae60'}
prod_short = {'Chips 100g':'Chips','Butter Biscuits 200g':'Biscuits',
              'Instant Noodles Pack':'Noodles','Mango Juice 1L':'Mango Juice'}

# ── Aggregate monthly per product ─────────────────────────────────────────
monthly = defaultdict(lambda: defaultdict(lambda: {
    'units':0,'revenue':0,'ad_spend':0,'returns':0,'return_cost':0,
    'user_growth':[],'unit_cost':[],'days':0,'cost_of_goods':0
}))

for row in rows:
    dt  = datetime.datetime.strptime(row['Date'],'%Y-%m-%d')
    p   = row['Product']
    key = (dt.year, dt.month)
    u   = flt(row['Units Sold'])
    pr  = flt(row['Price'])
    uc  = flt(row['Unit Cost'])
    d   = monthly[p][key]
    d['units']      += u
    d['revenue']    += u * pr
    d['cost_of_goods'] += u * uc
    d['ad_spend']   += flt(row['Ad Spend'])
    d['returns']    += flt(row['Returns & Cancellations'])
    d['return_cost']+= flt(row['Returns & Cancellation Cost'])
    d['user_growth'].append(flt(row['User Base Growth']))
    d['unit_cost'].append(uc)
    d['days']       += 1

# All month keys sorted
all_keys = sorted(set(k for p in products for k in monthly[p]))
all_labels = [f"{datetime.date(y,m,1).strftime('%b %Y')}" for y,m in all_keys]

def series(p, field, transform=None):
    vals = []
    for k in all_keys:
        v = monthly[p][k].get(field, 0)
        if isinstance(v, list): v = avg(v)
        vals.append(round(transform(v) if transform else v, 2))
    return vals

# ── Also build combined-all-products monthly totals ───────────────────────
combined = defaultdict(lambda: {
    'revenue':0,'cost_of_goods':0,'ad_spend':0,
    'returns':0,'return_cost':0,'user_growth':[]
})
for row in rows:
    dt  = datetime.datetime.strptime(row['Date'],'%Y-%m-%d')
    key = (dt.year, dt.month)
    u   = flt(row['Units Sold'])
    pr  = flt(row['Price'])
    uc  = flt(row['Unit Cost'])
    d   = combined[key]
    d['revenue']      += u * pr
    d['cost_of_goods']+= u * uc
    d['ad_spend']     += flt(row['Ad Spend'])
    d['returns']      += flt(row['Returns & Cancellations'])
    d['return_cost']  += flt(row['Returns & Cancellation Cost'])
    d['user_growth'].append(flt(row['User Base Growth']))

comb_revenue    = [round(combined[k]['revenue'],0)    for k in all_keys]
comb_cogs       = [round(combined[k]['cost_of_goods'],0) for k in all_keys]
comb_gross      = [round(combined[k]['revenue']-combined[k]['cost_of_goods'],0) for k in all_keys]
comb_ad         = [round(combined[k]['ad_spend'],0)   for k in all_keys]
comb_returns    = [round(combined[k]['returns'],0)    for k in all_keys]
comb_ret_cost   = [round(combined[k]['return_cost'],0) for k in all_keys]
comb_user_growth= [round(avg(combined[k]['user_growth']),1) for k in all_keys]

# Per-product monthly units (for relative sales)
prod_units = {p: [round(monthly[p][k]['units'],0) for k in all_keys] for p in products}
prod_revenue = {p: [round(monthly[p][k]['revenue'],0) for k in all_keys] for p in products}
prod_returns = {p: [round(monthly[p][k]['returns'],0) for k in all_keys] for p in products}
prod_ret_cost= {p: [round(monthly[p][k]['return_cost'],0) for k in all_keys] for p in products}

# ── Chart helper ──────────────────────────────────────────────────────────
def line_ds(label, data, color, dash=[], width=2.5, fill=False, y_axis='y', opacity=1.0):
    r,g,b = int(color[1:3],16),int(color[3:5],16),int(color[5:7],16)
    ds = {
        'label': label, 'data': data,
        'borderColor': color if opacity==1 else f'rgba({r},{g},{b},{opacity})',
        'backgroundColor': f'rgba({r},{g},{b},0.15)',
        'borderWidth': width, 'fill': fill,
        'tension': 0.3, 'pointRadius': 2,
    }
    if dash: ds['borderDash'] = dash
    if y_axis != 'y': ds['yAxisID'] = y_axis
    return ds

def bar_ds(label, data, color, y_axis='y', opacity=0.8):
    r,g,b = int(color[1:3],16),int(color[3:5],16),int(color[5:7],16)
    return {
        'label': label, 'data': data, 'type': 'bar',
        'backgroundColor': f'rgba({r},{g},{b},{opacity})',
        'borderColor': color, 'borderWidth': 1,
        'yAxisID': y_axis
    }

labels_js = json.dumps(all_labels)

# ════════════════════════════════════════════════════════════════
# CHART 1: User Base Growth (overall trend + per-product split)
# ════════════════════════════════════════════════════════════════
ub_prod_datasets = []
for p in products:
    ub = [round(avg(monthly[p][k]['user_growth']),1) for k in all_keys]
    ub_prod_datasets.append(line_ds(prod_short[p], ub, colors[p], width=2))

# ════════════════════════════════════════════════════════════════
# CHART 2: User Base Growth vs Ad Spend
# ════════════════════════════════════════════════════════════════
# Scatter: x = ad_spend, y = user_growth per product per month
scatter_by_product = {}
for p in products:
    pts = []
    for k in all_keys:
        ad = monthly[p][k]['ad_spend']
        ug = avg(monthly[p][k]['user_growth'])
        pts.append({'x': round(ad,0), 'y': round(ug,1)})
    scatter_by_product[p] = pts

scatter_ds = []
for p in products:
    r,g,b = int(colors[p][1:3],16),int(colors[p][3:5],16),int(colors[p][5:7],16)
    scatter_ds.append({
        'label': prod_short[p],
        'data': scatter_by_product[p],
        'backgroundColor': f'rgba({r},{g},{b},0.55)',
        'pointRadius': 5, 'pointHoverRadius': 7
    })

# ════════════════════════════════════════════════════════════════
# CHART 3: Returns & Cancellations + Cost
# ════════════════════════════════════════════════════════════════
ret_datasets = []
retcost_datasets = []
for p in products:
    ret_datasets.append(bar_ds(prod_short[p], prod_returns[p], colors[p], opacity=0.7))
    retcost_datasets.append(bar_ds(prod_short[p], prod_ret_cost[p], colors[p], opacity=0.7))

# ════════════════════════════════════════════════════════════════
# CHART 4: Company Revenue Growth (Revenue, COGS, Gross Profit)
# ════════════════════════════════════════════════════════════════
rev_datasets = [
    line_ds('Total Revenue', comb_revenue, '#2980b9', width=3, fill=False),
    line_ds('Cost of Goods Sold (COGS)', comb_cogs, '#e74c3c', dash=[5,3], width=2),
    line_ds('Gross Profit', comb_gross, '#27ae60', width=2.5, fill=True),
]

# ════════════════════════════════════════════════════════════════
# CHART 5: Relative Sales Comparison (% of total each month)
# ════════════════════════════════════════════════════════════════
total_units_per_month = [sum(prod_units[p][i] for p in products) for i in range(len(all_keys))]
relative_ds = []
for p in products:
    pct = [round(prod_units[p][i]/total_units_per_month[i]*100,1)
           if total_units_per_month[i] else 0 for i in range(len(all_keys))]
    r,g,b = int(colors[p][1:3],16),int(colors[p][3:5],16),int(colors[p][5:7],16)
    relative_ds.append({
        'label': prod_short[p], 'data': pct,
        'backgroundColor': f'rgba({r},{g},{b},0.8)',
        'borderColor': colors[p], 'borderWidth':1, 'type':'bar'
    })

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>FreshBite Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  body{{font-family:'Segoe UI',Arial,sans-serif;background:#f0f2f5;margin:0;padding:24px;color:#222;}}
  h1{{text-align:center;color:#2c3e50;margin-bottom:4px;font-size:1.8rem;}}
  .tagline{{text-align:center;color:#7f8c8d;margin-bottom:30px;font-size:.95rem;}}
  .section{{margin-bottom:44px;}}
  .section-title{{font-size:1.15rem;font-weight:700;color:#2c3e50;border-left:5px solid #2980b9;
    padding-left:12px;margin-bottom:16px;}}
  .card-row{{display:grid;gap:20px;margin-bottom:0;}}
  .card-row.cols-2{{grid-template-columns:1fr 1fr;}}
  .card-row.cols-1{{grid-template-columns:1fr;}}
  .card{{background:#fff;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.07);padding:20px 24px;}}
  .card h4{{margin:0 0 12px 0;text-align:center;color:#2c3e50;font-size:1rem;}}
  .insight{{background:#eaf3fb;border-left:4px solid #2980b9;border-radius:4px;
    padding:10px 16px;font-size:.85rem;color:#1a3a4a;line-height:1.7;margin-top:14px;}}
  .warn{{background:#fff3cd;border-left:4px solid #f39c12;border-radius:4px;
    padding:10px 16px;font-size:.85rem;color:#4a3700;line-height:1.7;margin-top:14px;}}
</style>
</head>
<body>
<h1>FreshBite Foods — Analytics Dashboard</h1>
<p class="tagline">Jan 2023 – Jun 2026 &nbsp;|&nbsp; All Products &nbsp;|&nbsp; Mumbai · Delhi · Bengaluru</p>

<!-- ═══ 1. USER BASE GROWTH ═══ -->
<div class="section">
  <div class="section-title">1. User Base Growth</div>
  <div class="card-row cols-2">
    <div class="card">
      <h4>Monthly Average User Base Growth — All Products</h4>
      <canvas id="ubOverall" height="220"></canvas>
      <div class="insight">📈 Tracks how many new users (customers) each product is acquiring each month on average. A rising line means an expanding customer base; a flat or falling line means acquisition has stalled.</div>
    </div>
    <div class="card">
      <h4>User Base Growth per Product (Monthly Avg)</h4>
      <canvas id="ubPerProduct" height="220"></canvas>
      <div class="insight">📦 Compares acquisition velocity across products. Products diverging upward are gaining traction faster than the others.</div>
    </div>
  </div>
</div>

<!-- ═══ 2. USER BASE GROWTH vs AD SPEND ═══ -->
<div class="section">
  <div class="section-title">2. User Base Growth vs Ad Spend</div>
  <div class="card-row cols-2">
    <div class="card">
      <h4>Ad Spend vs User Base Growth — Monthly Trend</h4>
      <canvas id="ubVsAdLine" height="220"></canvas>
      <div class="insight">📣 Overlays total monthly Ad Spend (bar) against overall User Base Growth (line). When ad spend rises and user growth follows, advertising is acquiring customers effectively.</div>
    </div>
    <div class="card">
      <h4>Ad Spend vs User Base Growth — Scatter (per Product)</h4>
      <canvas id="ubVsAdScatter" height="220"></canvas>
      <div class="insight">🔍 Each dot = one product in one month. Upward-right clusters indicate higher ad spend leads to higher user growth for that product. A flat or scattered cluster means ad spend isn't converting to new users.</div>
    </div>
  </div>
</div>

<!-- ═══ 3. RETURNS & CANCELLATIONS ═══ -->
<div class="section">
  <div class="section-title">3. Returns & Cancellations</div>
  <div class="card-row cols-2">
    <div class="card">
      <h4>Monthly Returns & Cancellations (Units) by Product</h4>
      <canvas id="retUnits" height="220"></canvas>
      <div class="warn">⚠️ High returns signal product quality issues, mismatched customer expectations, or fulfilment problems. A rising trend here while sales are rising is a red flag.</div>
    </div>
    <div class="card">
      <h4>Monthly Returns & Cancellation Cost (₹) by Product</h4>
      <canvas id="retCost" height="220"></canvas>
      <div class="warn">⚠️ The financial cost of returns — includes refunds, restocking, and logistics. This directly erodes gross profit.</div>
    </div>
  </div>
</div>

<!-- ═══ 4. COMPANY REVENUE GROWTH ═══ -->
<div class="section">
  <div class="section-title">4. Company Revenue Growth</div>
  <div class="card-row cols-2">
    <div class="card">
      <h4>Revenue vs Cost of Goods Sold vs Gross Profit (Monthly)</h4>
      <canvas id="revenueGrowth" height="220"></canvas>
      <div class="insight">💰 The widening gap between Revenue (blue) and COGS (red) is your gross profit margin expanding. A healthy company sees the green Gross Profit band growing over time.</div>
    </div>
    <div class="card">
      <h4>Revenue by Product — Monthly Contribution</h4>
      <canvas id="revenueByProduct" height="220"></canvas>
      <div class="insight">💡 Shows which products are driving the most revenue each month and how their relative contributions shift over time.</div>
    </div>
  </div>
</div>

<!-- ═══ 5. RELATIVE SALES COMPARISON ═══ -->
<div class="section">
  <div class="section-title">5. Relative Sales Comparison</div>
  <div class="card-row cols-2">
    <div class="card">
      <h4>Product Market Share of Units Sold (% of monthly total)</h4>
      <canvas id="relativeUnits" height="220"></canvas>
      <div class="insight">🥧 100% stacked bar — each segment shows a product's share of total units sold that month. A growing segment = gaining market share within your portfolio.</div>
    </div>
    <div class="card">
      <h4>Absolute Monthly Units Sold by Product</h4>
      <canvas id="absoluteUnits" height="220"></canvas>
      <div class="insight">📊 Side-by-side bars for a direct volume comparison. Use this to see which product leads in raw sales volume vs which leads in share.</div>
    </div>
  </div>
</div>

<script>
const labels = {labels_js};

// ── Chart 1a: UB Overall ───────────────────────────────────────────────
new Chart('ubOverall', {{
  type:'line',
  data:{{ labels, datasets:[{line_ds('Overall Avg User Growth', comb_user_growth, '#2980b9', width=3, fill=True).__repr__().replace("True","true").replace("False","false")}] }},
  options:{{ responsive:true, animation:false,
    interaction:{{mode:'index',intersect:false}},
    scales:{{
      x:{{ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{title:{{display:true,text:'Avg New Users / Day'}}}}
    }}
  }}
}});

// ── Chart 1b: UB per Product ──────────────────────────────────────────
new Chart('ubPerProduct', {{
  type:'line',
  data:{{ labels, datasets:{json.dumps(ub_prod_datasets)} }},
  options:{{ responsive:true, animation:false,
    interaction:{{mode:'index',intersect:false}},
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{title:{{display:true,text:'Avg New Users / Day'}}}}
    }}
  }}
}});

// ── Chart 2a: UB vs Ad Spend Line ─────────────────────────────────────
new Chart('ubVsAdLine', {{
  type:'bar',
  data:{{ labels, datasets:[
    {{ type:'bar', label:'Total Ad Spend (₹)', data:{json.dumps(comb_ad)},
      backgroundColor:'rgba(41,128,185,0.3)', borderColor:'#2980b9', borderWidth:1, yAxisID:'yAd' }},
    {{ type:'line', label:'Avg User Growth', data:{json.dumps(comb_user_growth)},
      borderColor:'#e74c3c', borderWidth:2.5, fill:false, tension:0.3, pointRadius:2, yAxisID:'y' }}
  ]}},
  options:{{ responsive:true, animation:false,
    interaction:{{mode:'index',intersect:false}},
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{position:'left', title:{{display:true,text:'User Growth (users/day)'}}}},
      yAd:{{position:'right', title:{{display:true,text:'Ad Spend (₹)'}}, grid:{{drawOnChartArea:false}}}}
    }}
  }}
}});

// ── Chart 2b: Scatter Ad vs UB ────────────────────────────────────────
new Chart('ubVsAdScatter', {{
  type:'scatter',
  data:{{ datasets:{json.dumps(scatter_ds)} }},
  options:{{ responsive:true, animation:false,
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{title:{{display:true,text:'Monthly Ad Spend (₹)'}}}},
      y:{{title:{{display:true,text:'Avg User Base Growth (users/day)'}}}}
    }}
  }}
}});

// ── Chart 3a: Returns Units ───────────────────────────────────────────
new Chart('retUnits', {{
  type:'bar',
  data:{{ labels, datasets:{json.dumps(ret_datasets)} }},
  options:{{ responsive:true, animation:false,
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{stacked:true, ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{stacked:true, title:{{display:true,text:'Units Returned / Month'}}}}
    }}
  }}
}});

// ── Chart 3b: Returns Cost ────────────────────────────────────────────
new Chart('retCost', {{
  type:'bar',
  data:{{ labels, datasets:{json.dumps(retcost_datasets)} }},
  options:{{ responsive:true, animation:false,
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{stacked:true, ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{stacked:true, title:{{display:true,text:'Return Cost (₹) / Month'}}}}
    }}
  }}
}});

// ── Chart 4a: Revenue Growth ──────────────────────────────────────────
new Chart('revenueGrowth', {{
  type:'line',
  data:{{ labels, datasets:{json.dumps(rev_datasets)} }},
  options:{{ responsive:true, animation:false,
    interaction:{{mode:'index',intersect:false}},
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{title:{{display:true,text:'Amount (₹)'}}}}
    }}
  }}
}});

// ── Chart 4b: Revenue by Product ──────────────────────────────────────
const revByProd = {json.dumps([bar_ds(prod_short[p], prod_revenue[p], colors[p], opacity=0.75) for p in products])};
new Chart('revenueByProduct', {{
  type:'bar',
  data:{{ labels, datasets:revByProd }},
  options:{{ responsive:true, animation:false,
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{stacked:true, ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{stacked:true, title:{{display:true,text:'Revenue (₹)'}}}}
    }}
  }}
}});

// ── Chart 5a: Relative % Share ────────────────────────────────────────
new Chart('relativeUnits', {{
  type:'bar',
  data:{{ labels, datasets:{json.dumps(relative_ds)} }},
  options:{{ responsive:true, animation:false,
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{stacked:true, ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{stacked:true, max:100, title:{{display:true,text:'% of Total Units Sold'}}}}
    }}
  }}
}});

// ── Chart 5b: Absolute Units Side by Side ─────────────────────────────
const absProd = {json.dumps([bar_ds(prod_short[p], prod_units[p], colors[p], opacity=0.75) for p in products])};
new Chart('absoluteUnits', {{
  type:'bar',
  data:{{ labels, datasets:absProd }},
  options:{{ responsive:true, animation:false,
    plugins:{{legend:{{position:'top'}}}},
    scales:{{
      x:{{ticks:{{maxTicksLimit:18,maxRotation:45}}}},
      y:{{title:{{display:true,text:'Total Units Sold / Month'}}}}
    }}
  }}
}});
</script>
</body>
</html>"""

with open('freshbite_dashboard.html','w') as f:
    f.write(html)
print("Done! Generated freshbite_dashboard.html")
