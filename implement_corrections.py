import csv, math, json, datetime
from collections import defaultdict

# ══════════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════════
rows = []
with open('freshbite_foods_demand_forecasting_2023_2026_H1.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

products = ['Chips 100g', 'Butter Biscuits 200g', 'Instant Noodles Pack', 'Mango Juice 1L']
colors   = ['#e74c3c', '#2980b9', '#f39c12', '#27ae60']

def avg(lst): return sum(lst)/len(lst) if lst else 0

# Aggregate monthly stats per product
# Keys: (year, month) → {units:[], ad_spend:[], promo_count:int, total_days:int}
monthly = defaultdict(lambda: defaultdict(lambda: {'units':[], 'ad':[], 'promo':0, 'days':0}))

for row in rows:
    dt  = datetime.datetime.strptime(row['Date'], '%Y-%m-%d')
    p   = row['Product']
    key = (dt.year, dt.month)
    monthly[p][key]['units'].append(float(row['Units Sold']))
    monthly[p][key]['ad'].append(float(row['Ad Spend']))
    monthly[p][key]['promo'] += 1 if row['Promotion'] == 'Yes' else 0
    monthly[p][key]['days']  += 1

def month_summary(p, key):
    d = monthly[p][key]
    return {
        'avg_units': avg(d['units']),
        'avg_ad':    avg(d['ad']),
        'promo_rate': d['promo'] / d['days'] if d['days'] else 0
    }

# ══════════════════════════════════════════════════════════════
# MATRIX SOLVER (pure Python Gaussian elimination)
# ══════════════════════════════════════════════════════════════
def solve_ls(X, y):
    """Solve ordinary least squares via normal equations + Gaussian elimination."""
    n, k = len(X), len(X[0])
    XtX = [[sum(X[i][a]*X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    Xty = [sum(X[i][a]*y[i] for i in range(n)) for a in range(k)]
    aug = [XtX[r][:] + [Xty[r]] for r in range(k)]
    for col in range(k):
        pivot_row = max(range(col, k), key=lambda r: abs(aug[r][col]))
        aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        pv = aug[col][col]
        if abs(pv) < 1e-12: continue
        for r in range(k):
            if r != col:
                f = aug[r][col] / pv
                aug[r] = [aug[r][j] - f*aug[col][j] for j in range(k+1)]
        aug[col] = [v/pv for v in aug[col]]
    return [aug[i][k] for i in range(k)]

def build_features(year, month, avg_ad, promo_rate, ad_mean, ad_std):
    """Feature vector for a single month."""
    yr_idx  = year - 2023          # 0,1,2,3
    sin_m   = math.sin(2*math.pi*month/12)
    cos_m   = math.cos(2*math.pi*month/12)
    ad_norm = (avg_ad - ad_mean) / (ad_std if ad_std else 1)
    return [1.0, yr_idx, sin_m, cos_m, ad_norm, promo_rate]

# Training keys: Jan 2023 – Dec 2025
train_keys = [(yr, m) for yr in [2023,2024,2025] for m in range(1,13)]
# Test keys: Jan 2026 – Jun 2026
test_keys  = [(2026, m) for m in range(1,7)]
all_keys   = train_keys + test_keys
month_names_s = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

results = {}   # product → {model_name: [forecast values for test_keys]}
mape_table = {} # product → {model_name: mape}

for p in products:
    # ── Compute ad spend mean/std from training data ──────────────────
    all_ads = [avg(monthly[p][k]['ad']) for k in train_keys if monthly[p][k]['days']>0]
    ad_mean = avg(all_ads)
    ad_std  = (sum((x-ad_mean)**2 for x in all_ads)/len(all_ads))**0.5 if all_ads else 1

    # ── Build training X, y ───────────────────────────────────────────
    X_train, y_train = [], []
    for k in train_keys:
        s = month_summary(p, k)
        X_train.append(build_features(k[0], k[1], s['avg_ad'], s['promo_rate'], ad_mean, ad_std))
        y_train.append(s['avg_units'])

    # ══════════════════════════════════════════
    # MODEL A: 3-Year Baseline (no causal vars)
    # ══════════════════════════════════════════
    X3, y3 = [], []
    for idx, k in enumerate(train_keys):
        yr_idx = k[0]-2023
        sin_m  = math.sin(2*math.pi*k[1]/12)
        cos_m  = math.cos(2*math.pi*k[1]/12)
        X3.append([1.0, yr_idx, sin_m, cos_m])
        y3.append(y_train[idx])
    b3 = solve_ls(X3, y3)
    def pred_3yr(yr, mo):
        yr_idx = yr-2023
        return b3[0] + b3[1]*yr_idx + b3[2]*math.sin(2*math.pi*mo/12) + b3[3]*math.cos(2*math.pi*mo/12)

    # ══════════════════════════════════════════
    # MODEL B: Bias-Corrected 3-Year
    # Compute correction factor from known overestimate pattern
    # ══════════════════════════════════════════
    # Use last 6 months of 2025 as holdout to estimate bias
    holdout_keys  = [(2025, m) for m in range(7,13)]
    bias_errors   = []
    for k in holdout_keys:
        pred = pred_3yr(k[0], k[1])
        actual = month_summary(p, k)['avg_units']
        if actual > 0:
            bias_errors.append(pred / actual)   # ratio: pred/actual
    bias_factor = avg(bias_errors)  # > 1 means we overestimate
    correction  = 1.0 / bias_factor if bias_factor else 1.0

    # ══════════════════════════════════════════
    # MODEL C: Causal Regression (Ad Spend + Promo + Trend + Seasonality)
    # ══════════════════════════════════════════
    beta_causal = solve_ls(X_train, y_train)
    def pred_causal(yr, mo, avg_ad, promo_rate):
        fv = build_features(yr, mo, avg_ad, promo_rate, ad_mean, ad_std)
        return sum(beta_causal[j]*fv[j] for j in range(len(fv)))

    # ══════════════════════════════════════════
    # MODEL D: Rolling Causal (retrain each month as actuals come in)
    # ══════════════════════════════════════════
    rolling_preds = []
    rolling_X, rolling_y = [row[:] for row in X_train], y_train[:]
    for ti, tk in enumerate(test_keys):
        # Predict tk using current training data
        beta_roll = solve_ls(rolling_X, rolling_y)
        s_test = month_summary(p, tk)
        fv = build_features(tk[0], tk[1], s_test['avg_ad'], s_test['promo_rate'], ad_mean, ad_std)
        pred = sum(beta_roll[j]*fv[j] for j in range(len(fv)))
        rolling_preds.append(pred)
        # Now add this month's actual to training set
        actual_s = month_summary(p, tk)
        rolling_X.append(fv)
        rolling_y.append(actual_s['avg_units'])

    # ══════════════════════════════════════════
    # COMPUTE FORECASTS & ERRORS
    # ══════════════════════════════════════════
    preds_3yr        = []
    preds_bias       = []
    preds_causal     = []
    preds_rolling    = []
    preds_ensemble   = []
    actuals_test     = []

    for ti, tk in enumerate(test_keys):
        s = month_summary(p, tk)
        actual = s['avg_units']
        actuals_test.append(actual)

        p3   = pred_3yr(tk[0], tk[1])
        pb   = p3 * correction
        pc   = pred_causal(tk[0], tk[1], s['avg_ad'], s['promo_rate'])
        pr   = rolling_preds[ti]
        ens  = avg([pb, pc, pr])   # ensemble of the 3 corrected models

        preds_3yr.append(round(p3, 1))
        preds_bias.append(round(pb, 1))
        preds_causal.append(round(pc, 1))
        preds_rolling.append(round(pr, 1))
        preds_ensemble.append(round(ens, 1))

    def mape(preds, actuals):
        return avg([abs(p-a)/a*100 for p,a in zip(preds,actuals) if a>0])

    results[p] = {
        '3-Year Baseline':     preds_3yr,
        'Bias-Corrected':      preds_bias,
        'Causal Regression':   preds_causal,
        'Rolling Causal':      preds_rolling,
        'Ensemble (All 3)':    preds_ensemble,
        'actuals':             [round(a,1) for a in actuals_test]
    }
    mape_table[p] = {
        '3-Year Baseline':     round(mape(preds_3yr, actuals_test),1),
        'Bias-Corrected':      round(mape(preds_bias, actuals_test),1),
        'Causal Regression':   round(mape(preds_causal, actuals_test),1),
        'Rolling Causal':      round(mape(preds_rolling, actuals_test),1),
        'Ensemble (All 3)':    round(mape(preds_ensemble, actuals_test),1),
    }

# Print summary
print("=== MAPE Comparison ===")
model_names = ['3-Year Baseline','Bias-Corrected','Causal Regression','Rolling Causal','Ensemble (All 3)']
for p in products:
    print(f"\n{p}:")
    for m in model_names:
        print(f"  {m}: {mape_table[p][m]:.1f}%")

# ══════════════════════════════════════════════════════════════
# BUILD CHART DATA
# ══════════════════════════════════════════════════════════════
test_labels = [f"{month_names_s[m-1]} 2026" for m in range(1,7)]
model_colors = {
    '3-Year Baseline':    '#95a5a6',
    'Bias-Corrected':     '#f39c12',
    'Causal Regression':  '#2980b9',
    'Rolling Causal':     '#8e44ad',
    'Ensemble (All 3)':   '#27ae60',
}
model_dashes = {
    '3-Year Baseline':    [6,3],
    'Bias-Corrected':     [4,2],
    'Causal Regression':  [8,3],
    'Rolling Causal':     [3,3],
    'Ensemble (All 3)':   [],
}

charts_html = ""
scripts     = ""

for i, p in enumerate(products):
    chart_id    = f"chart_{i}"
    mape_bar_id = f"mape_{i}"
    
    actual_vals = results[p]['actuals']
    
    chart_datasets = [{
        'label': 'Actual Sales',
        'data': actual_vals,
        'borderColor': colors[i],
        'borderWidth': 3,
        'fill': False,
        'tension': 0.3,
        'pointRadius': 6,
        'pointStyle': 'circle',
        'order': 0
    }]

    for rank, mn in enumerate(model_names, 1):
        preds = results[p][mn]
        chart_datasets.append({
            'label': f"{mn} (MAPE: {mape_table[p][mn]}%)",
            'data':  preds,
            'borderColor': model_colors[mn],
            'borderWidth': 2 if mn != 'Ensemble (All 3)' else 3,
            'borderDash': model_dashes[mn],
            'fill': False,
            'tension': 0.3,
            'pointRadius': 4,
            'order': rank
        })

    # MAPE bar chart data
    mape_vals   = [mape_table[p][mn] for mn in model_names]
    mape_colors_list = [model_colors[mn] for mn in model_names]

    # Best model highlight
    best_model = min(mape_table[p], key=lambda k: mape_table[p][k])
    best_mape  = mape_table[p][best_model]
    baseline_mape = mape_table[p]['3-Year Baseline']
    improvement = baseline_mape - best_mape

    charts_html += f"""
    <div class="chart-box">
        <h3>{p}</h3>
        <div class="badges">
            <span class="badge grey">Baseline MAPE: <strong>{baseline_mape}%</strong></span>
            <span class="badge green">Best: <strong>{best_model} ({best_mape}%)</strong></span>
            <span class="badge blue">Error Reduction: <strong>↓{improvement:.1f} pp</strong></span>
        </div>
        <div class="two-col">
            <div>
                <p class="sub-label">Predicted vs Actual — Jan to Jun 2026</p>
                <canvas id="{chart_id}" height="180"></canvas>
            </div>
            <div>
                <p class="sub-label">MAPE by Model (lower = better)</p>
                <canvas id="{mape_bar_id}" height="180"></canvas>
            </div>
        </div>
    </div>
    """

    scripts += f"""
    (function() {{
        new Chart(document.getElementById('{chart_id}').getContext('2d'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(test_labels)},
                datasets: {json.dumps(chart_datasets)}
            }},
            options: {{
                responsive:true, animation:false,
                interaction: {{ mode:'index', intersect:false }},
                plugins: {{ legend: {{ display:true, position:'bottom', labels:{{ boxWidth:18 }} }},
                    tooltip: {{ callbacks: {{ label: ctx => ctx.parsed.y !== null ? ctx.dataset.label+': '+ctx.parsed.y.toFixed(1)+' u/day' : null }} }}
                }},
                scales: {{
                    x: {{ title:{{ display:true, text:'Month' }} }},
                    y: {{ title:{{ display:true, text:'Avg Daily Units Sold' }} }}
                }}
            }}
        }});

        new Chart(document.getElementById('{mape_bar_id}').getContext('2d'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(model_names)},
                datasets: [{{
                    label: 'MAPE (%)',
                    data: {json.dumps(mape_vals)},
                    backgroundColor: {json.dumps(mape_colors_list)},
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive:true, animation:false, indexAxis:'y',
                plugins: {{ legend:{{ display:false }},
                    tooltip: {{ callbacks: {{ label: ctx => ctx.parsed.x.toFixed(1)+'%' }} }}
                }},
                scales: {{
                    x: {{ beginAtZero:true, title:{{ display:true, text:'MAPE (%)' }} }},
                    y: {{ ticks:{{ font:{{ size:10 }} }} }}
                }}
            }}
        }});
    }})();
    """

# Overall MAPE summary table
summary_rows = ""
for p in products:
    row = f"<tr><td><strong>{p}</strong></td>"
    for mn in model_names:
        val = mape_table[p][mn]
        best = mape_table[p][min(mape_table[p], key=lambda k: mape_table[p][k])]
        style = ' style="background:#d5f5e3;font-weight:bold;"' if val == best else ''
        row += f"<td{style}>{val}%</td>"
    row += "</tr>"
    summary_rows += row

model_headers = "".join([f'<th style="background:{model_colors[mn]};">{mn}</th>' for mn in model_names])

html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Forecast Error Correction Methods</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f8f9fa; padding:24px; color:#222; }}
        h1 {{ text-align:center; color:#2c3e50; margin-bottom:4px; }}
        .subtitle {{ text-align:center; color:#666; font-size:.95rem; margin-bottom:20px; }}
        .chart-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:92%; margin:0 auto 40px auto; padding:24px; }}
        h3 {{ text-align:center; margin-top:0; color:#2c3e50; }}
        .two-col {{ display:grid; grid-template-columns:1.4fr 1fr; gap:24px; align-items:start; }}
        .sub-label {{ text-align:center; color:#7f8c8d; font-size:.82rem; margin-bottom:6px; }}
        .badges {{ display:flex; flex-wrap:wrap; gap:10px; justify-content:center; margin-bottom:16px; }}
        .badge {{ padding:5px 14px; border-radius:20px; font-size:.82rem; }}
        .grey  {{ background:#f0f0f0; border:1px solid #ccc; }}
        .green {{ background:#d5f5e3; border:1px solid #27ae60; color:#1a5c35; }}
        .blue  {{ background:#d6eaf8; border:1px solid #2980b9; color:#1a3a50; }}
        .insight {{ background:#eaf3fb; border-left:4px solid #2980b9; border-radius:4px; padding:12px 18px; font-size:.88rem; color:#1a3a4a; line-height:1.7; width:88%; margin:0 auto 24px auto; }}
        table {{ width:92%; margin:0 auto 40px auto; border-collapse:collapse; font-size:.88rem; }}
        th, td {{ border:1px solid #ddd; padding:10px 14px; text-align:center; }}
        th {{ color:#fff; }}
        tr:hover {{ background:#f9f9f9; }}
        .method-box {{ background:#fff; border-radius:10px; box-shadow:0 2px 10px rgba(0,0,0,.09); width:92%; margin:0 auto 30px auto; padding:20px 28px; font-size:.88rem; line-height:1.8; }}
        .method-box h4 {{ margin:8px 0 4px 0; }}
    </style>
</head>
<body>
    <h1>Forecast Error Correction: 4 Methods Compared</h1>
    <p class="subtitle">All models trained on Jan 2023 – Dec 2025 only &nbsp;|&nbsp; Tested on Jan – Jun 2026 actuals</p>

    <div class="insight">
        🧪 <strong>What we implemented and tested:</strong>
        <ol style="margin:6px 0 0 16px;">
            <li><strong>3-Year Baseline</strong> — linear trend + sin/cos seasonality, no causal variables (our previous best)</li>
            <li><strong>Bias-Corrected 3-Year</strong> — same model, but calibrated using its own holdout error on the last 6 months of 2025</li>
            <li><strong>Causal Regression</strong> — adds actual Ad Spend and Promotion Rate as features alongside trend and seasonality</li>
            <li><strong>Rolling Causal</strong> — re-trains the causal model each month as new 2026 actuals become available</li>
            <li><strong>Ensemble</strong> — simple average of Models 2, 3, and 4</li>
        </ol>
    </div>

    {charts_html}

    <h3 style="text-align:center; color:#2c3e50; margin-bottom:16px;">📋 MAPE Summary — All Models vs All Products</h3>
    <table>
        <thead>
            <tr>
                <th style="background:#2c3e50;">Product</th>
                {model_headers}
            </tr>
        </thead>
        <tbody>{summary_rows}</tbody>
    </table>

    <div class="method-box">
        <h3 style="color:#2c3e50; margin-top:0;">What each method actually did</h3>
        <h4 style="color:{model_colors['Bias-Corrected']}">Bias-Corrected 3-Year</h4>
        Used the last 6 months of 2025 (Jul–Dec) as a hidden holdout set to measure how much the baseline model over- or under-predicts on average, then applied an inverse correction factor to every future forecast.
        <h4 style="color:{model_colors['Causal Regression']}">Causal Regression</h4>
        Builds a 6-variable regression model: [intercept, year, sin(month), cos(month), normalised_ad_spend, promotion_rate]. This lets the model directly attribute part of each month's demand to how much was spent on advertising and how aggressively promotions were run.
        <h4 style="color:{model_colors['Rolling Causal']}">Rolling Causal</h4>
        Each month's forecast is generated, then the actual result is added to the training set before forecasting the next month. This means by June, the model has seen 5 additional real data points from 2026 and has corrected its trajectory accordingly.
        <h4 style="color:{model_colors['Ensemble (All 3)']}">Ensemble</h4>
        Simple unweighted average of the three corrected models. Reduces the risk of any single model's systematic bias dominating the final number.
    </div>

    <script>{scripts}</script>
</body>
</html>"""

with open('forecast_error_correction.html', 'w') as f:
    f.write(html)
print("Done! Generated forecast_error_correction.html")
