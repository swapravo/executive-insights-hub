"""
Expand freshbite_foods_demand_forecasting_2025.csv to a 3.5-year dataset (2023 – H1 2026).

Strategy:
- Keep all 2025 rows exactly as-is.
- Synthesise 2023, 2024, and H1 2026 (Jan-Jun) using statistics learnt from 2025:
    * Year-over-year growth: 2023 ≈ -15%, 2024 ≈ -7%, 2026 ≈ +7% vs 2025 baseline.
    * Monthly & day-of-week seasonality preserved per (product, location).
    * Promotion frequency, Ad Spend distribution, and inventory continuity replicated.
"""

import csv
import random
import math
from datetime import date, timedelta
from collections import defaultdict

random.seed(42)

SOURCE = "freshbite_foods_demand_forecasting_2025.csv"
OUTPUT = "freshbite_foods_demand_forecasting_2023_2026_H1.csv"

# ── 1. Load existing 2025 data ────────────────────────────────────────────────
rows_2025 = []
with open(SOURCE, newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for row in reader:
        rows_2025.append(row)

# Index 2025 data by (date, product, location)
data_2025 = {(r["Date"], r["Product"], r["Location"]): r for r in rows_2025}

# ── 2. Extract unique combos ──────────────────────────────────────────────────
products_meta = {}  # product -> {category, price}
for r in rows_2025:
    products_meta[r["Product"]] = {"category": r["Category"], "price": r["Price"]}

products  = sorted(products_meta.keys())
locations = sorted(set(r["Location"] for r in rows_2025))

# ── 3. Build per-(product, location) statistics from 2025 ────────────────────
monthly_avg = defaultdict(lambda: defaultdict(list))
for r in rows_2025:
    d   = date.fromisoformat(r["Date"])
    key = (r["Product"], r["Location"])
    monthly_avg[key][d.month].append(int(r["Units Sold"]))

monthly_mean = {}
for key, months in monthly_avg.items():
    monthly_mean[key] = {m: sum(v)/len(v) for m, v in months.items()}

dow_sums = defaultdict(lambda: defaultdict(list))
for r in rows_2025:
    d   = date.fromisoformat(r["Date"])
    key = (r["Product"], r["Location"])
    dow_sums[key][d.weekday()].append(int(r["Units Sold"]))

DOW_MAP = {0:"Monday",1:"Tuesday",2:"Wednesday",3:"Thursday",4:"Friday",5:"Saturday",6:"Sunday"}

dow_mean_all = {}
for key, dows in dow_sums.items():
    overall_mean = sum(v for vals in dows.values() for v in vals) / sum(len(vals) for vals in dows.values())
    dow_mean_all[key] = {dow: (sum(vals)/len(vals))/overall_mean for dow, vals in dows.items()}

promo_rate = {}
for p in products:
    for l in locations:
        promo_rows = [r for r in rows_2025 if r["Product"]==p and r["Location"]==l]
        promo_rate[(p,l)] = sum(1 for r in promo_rows if r["Promotion"]=="Yes") / len(promo_rows)

adspend_stats = defaultdict(list)
for r in rows_2025:
    adspend_stats[(r["Product"], r["Location"], r["Promotion"])].append(int(r["Ad Spend"]))

adspend_mean = {k: sum(v)/len(v) for k, v in adspend_stats.items()}
adspend_std  = {k: math.sqrt(sum((x - adspend_mean[k])**2 for x in v)/len(v))
                for k, v in adspend_stats.items() if len(v)>1}

# ── 4. Indian public holidays ─────────────────────────────────────────────────
def get_holidays(year):
    holidays = set()
    for d in [
        date(year, 1, 1), date(year, 1, 26), date(year, 3, 25),
        date(year, 4, 14), date(year, 8, 15), date(year, 10, 2),
        date(year, 12, 25),
    ]:
        holidays.add(d)
    diwali = {2023: date(2023, 11, 12), 2024: date(2024, 11, 1), 2025: date(2025, 10, 20)}
    if year in diwali:
        for i in range(-2, 3):
            holidays.add(diwali[year] + timedelta(days=i))
    return holidays

# Add 2026 fixed holidays (Jan-Jun window only)
def get_holidays_2026():
    holidays = set()
    for d in [
        date(2026, 1, 1),   # New Year
        date(2026, 1, 26),  # Republic Day
        date(2026, 3, 25),  # Holi (approx)
        date(2026, 4, 14),  # Ambedkar Jayanti
    ]:
        holidays.add(d)
    return holidays

holidays_by_year = {y: get_holidays(y) for y in [2023, 2024, 2025]}
holidays_by_year[2026] = get_holidays_2026()

# ── 5. Year-over-year growth factors ─────────────────────────────────────────
# 2026 is ~7% ahead of 2025 (consistent YOY growth trend)
YOY_FACTOR = {2023: 0.85, 2024: 0.93, 2025: 1.00, 2026: 1.07}

# ── 6. Generate rows for a given year ────────────────────────────────────────
def generate_year_rows(year):
    new_rows = []
    holidays = holidays_by_year.get(year, set())
    yoy = YOY_FACTOR[year]

    # Initialise opening inventory from 2025 Jan 1 scaled by yoy
    closing_inv = {}
    for p in products:
        for l in locations:
            ref_key = ("2025-01-01", p, l)
            if ref_key in data_2025:
                closing_inv[(p,l)] = int(int(data_2025[ref_key]["Opening Inventory"]) * yoy * random.uniform(0.9,1.1))
            else:
                closing_inv[(p,l)] = 1000

    current = date(year, 1, 1)
    end     = date(year, 12, 31)  # full year; for partial use generate_partial_year_rows

    while current <= end:
        dow_idx  = current.weekday()
        dow_name = DOW_MAP[dow_idx]
        is_holiday = "Yes" if current in holidays else "No"
        month = current.month

        for p in products:
            for l in locations:
                key  = (p, l)
                meta = products_meta[p]

                # Base units from monthly mean of 2025 scaled by YOY
                base_units = monthly_mean[key].get(month, 100) * yoy
                df         = dow_mean_all[key].get(dow_idx, 1.0)
                units      = base_units * df

                if is_holiday == "Yes":
                    units *= random.uniform(1.15, 1.25)

                units *= random.uniform(0.92, 1.08)

                is_promo = "Yes" if random.random() < promo_rate[key] else "No"
                if is_promo == "Yes":
                    units *= random.uniform(1.10, 1.20)

                units = max(1, round(units))

                as_key   = (p, l, is_promo)
                as_mean  = adspend_mean.get(as_key, 3000)
                as_std   = adspend_std.get(as_key, 500)
                ad_spend = max(0, round(random.gauss(as_mean, as_std)))

                opening = closing_inv[key]
                units_received = 0
                if random.random() < 0.25:
                    units_received = round(units * random.uniform(0.5, 2.0))
                closing = max(0, opening + units_received - units)
                closing_inv[key] = closing

                new_rows.append({
                    "Date":               str(current),
                    "Product":            p,
                    "Category":           meta["category"],
                    "Location":           l,
                    "Units Sold":         units,
                    "Price":              meta["price"],
                    "Promotion":          is_promo,
                    "Ad Spend":           ad_spend,
                    "Opening Inventory":  opening,
                    "Units Received":     units_received,
                    "Closing Inventory":  closing,
                    "Day of Week":        dow_name,
                    "Holiday":            is_holiday,
                })

        current += timedelta(days=1)
    return new_rows

# ── 7. Generator for a partial date range (used for 2026 H1) ─────────────────
def generate_partial_year_rows(year, start_date, end_date, seed_inventory=None):
    """Generate rows from start_date to end_date (inclusive) for a given year.
    seed_inventory: dict (product, location) -> opening inventory on start_date.
    If None, seeds from 2025 Jan 1 scaled by YOY.
    """
    new_rows = []
    holidays = holidays_by_year.get(year, set())
    yoy      = YOY_FACTOR.get(year, 1.00)

    closing_inv = {}
    if seed_inventory:
        closing_inv = dict(seed_inventory)
    else:
        for p in products:
            for l in locations:
                ref_key = ("2025-01-01", p, l)
                if ref_key in data_2025:
                    closing_inv[(p,l)] = int(int(data_2025[ref_key]["Opening Inventory"]) * yoy * random.uniform(0.9,1.1))
                else:
                    closing_inv[(p,l)] = 1000

    current = start_date
    while current <= end_date:
        dow_idx    = current.weekday()
        dow_name   = DOW_MAP[dow_idx]
        is_holiday = "Yes" if current in holidays else "No"
        month      = current.month

        for p in products:
            for l in locations:
                key  = (p, l)
                meta = products_meta[p]

                base_units = monthly_mean[key].get(month, 100) * yoy
                df         = dow_mean_all[key].get(dow_idx, 1.0)
                units      = base_units * df

                if is_holiday == "Yes":
                    units *= random.uniform(1.15, 1.25)

                units *= random.uniform(0.92, 1.08)

                is_promo = "Yes" if random.random() < promo_rate[key] else "No"
                if is_promo == "Yes":
                    units *= random.uniform(1.10, 1.20)

                units = max(1, round(units))

                as_key   = (p, l, is_promo)
                as_mean  = adspend_mean.get(as_key, 3000)
                as_std   = adspend_std.get(as_key, 500)
                ad_spend = max(0, round(random.gauss(as_mean, as_std)))

                opening        = closing_inv[key]
                units_received = 0
                if random.random() < 0.25:
                    units_received = round(units * random.uniform(0.5, 2.0))
                closing = max(0, opening + units_received - units)
                closing_inv[key] = closing

                new_rows.append({
                    "Date":               str(current),
                    "Product":            p,
                    "Category":           meta["category"],
                    "Location":           l,
                    "Units Sold":         units,
                    "Price":              meta["price"],
                    "Promotion":          is_promo,
                    "Ad Spend":           ad_spend,
                    "Opening Inventory":  opening,
                    "Units Received":     units_received,
                    "Closing Inventory":  closing,
                    "Day of Week":        dow_name,
                    "Holiday":            is_holiday,
                })

        current += timedelta(days=1)
    return new_rows, closing_inv


# ── 8. Generate and combine ───────────────────────────────────────────────────
print("Generating 2023 data...")
rows_2023 = generate_year_rows(2023)
print(f"  {len(rows_2023)} rows")

print("Generating 2024 data...")
rows_2024 = generate_year_rows(2024)
print(f"  {len(rows_2024)} rows")

# Build seed inventory for 2026 from the last 2025 row per (product, location)
print("Seeding 2026 inventory from 2025-12-31 closing inventory...")
seed_2026 = {}
for r in rows_2025:
    if r["Date"] == "2025-12-31":
        seed_2026[(r["Product"], r["Location"])] = int(r["Closing Inventory"])

print("Generating 2026 H1 data (Jan 1 – Jun 30)...")
rows_2026_h1, _ = generate_partial_year_rows(
    year       = 2026,
    start_date = date(2026, 1, 1),
    end_date   = date(2026, 6, 30),
    seed_inventory = seed_2026,
)
print(f"  {len(rows_2026_h1)} rows")

all_rows = rows_2023 + rows_2024 + rows_2025 + rows_2026_h1
print(f"\nTotal rows: {len(all_rows)}")

with open(OUTPUT, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_rows)

print(f"Saved to: {OUTPUT}")

dates = sorted(set(r["Date"] for r in all_rows))
print(f"Date range: {dates[0]} to {dates[-1]}")
print(f"Unique dates: {len(dates)}")

# Per-year summary
from collections import defaultdict as _dd
year_units = _dd(list)
for r in all_rows:
    year_units[r['Date'][:4]].append(int(r['Units Sold']))
print()
print("Year  | Rows  | Avg Units Sold")
print("-" * 34)
for yr in sorted(year_units):
    vals = year_units[yr]
    print(f"{yr}  | {len(vals):5d} | {sum(vals)/len(vals):.1f}")
