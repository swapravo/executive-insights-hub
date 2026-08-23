import csv
import random
from collections import defaultdict
from datetime import date

random.seed(42)

SOURCE = "/Users/swapravo/Documents/projects/demand_forcasting/freshbite_foods_demand_forecasting_2023_2026_H1.csv"
OUTPUT = "/Users/swapravo/Documents/projects/demand_forcasting/freshbite_foods_demand_forecasting_2023_2026_H1_updated.csv"

def main():
    rows = []
    with open(SOURCE, newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            rows.append(row)

    # Group by (Product, Location)
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["Product"], row["Location"])].append(row)

    new_fieldnames = fieldnames + ["Supplier Lead Time", "Unit Cost", "Returns & Cancellations", "Returns & Cancellation Cost", "User Base Growth"]

    for k, group in grouped.items():
        # Sort chronologically
        group.sort(key=lambda x: x["Date"])
        
        # Calculate 90th percentile of Units Sold to identify peak demands
        sales = sorted([int(r["Units Sold"]) for r in group])
        percentile_90 = sales[int(len(sales) * 0.9)]
        
        # Base lead time and cost
        base_lead_time = random.randint(2, 6)
        price = float(group[0]["Price"])
        base_cost = price * random.uniform(0.5, 0.7)
        
        current_inventory = int(group[0]["Opening Inventory"])
        
        for row in group:
            # Vary supplier lead time slightly
            row["Supplier Lead Time"] = max(1, base_lead_time + random.choices([-1, 0, 1], weights=[0.1, 0.8, 0.1])[0])
            
            # Vary unit cost slightly (simulate market fluctuations)
            cost = base_cost * random.uniform(0.95, 1.05)
            row["Unit Cost"] = round(cost, 2)
            
            units_sold = int(row["Units Sold"])
            units_received = int(row["Units Received"])
            
            # Update opening inventory for continuity
            row["Opening Inventory"] = current_inventory
            available = current_inventory + units_received
            
            # Add Returns & Cancellations
            returns = max(0, int(units_sold * random.uniform(0.01, 0.08)))
            row["Returns & Cancellations"] = returns
            
            # Add Returns & Cancellation Cost
            row["Returns & Cancellation Cost"] = round(returns * cost, 2)
            
            # Add User Base Growth
            ad_spend = float(row.get("Ad Spend", 0))
            user_growth = random.randint(5, 20) + int(ad_spend / random.uniform(100, 300))
            row["User Base Growth"] = user_growth
            
            # Determine if we should trigger a stockout
            if units_sold >= percentile_90 and random.random() < 0.3:
                # Trigger stockout
                if current_inventory <= units_sold:
                    units_received = units_sold - current_inventory
                else:
                    units_received = 0
                    units_sold = current_inventory
                
                row["Units Received"] = units_received
                row["Units Sold"] = units_sold
                row["Closing Inventory"] = 0
                current_inventory = 0
            else:
                # Normal day
                if available < units_sold:
                    # Previous days might have changed the inventory chain, cap units_sold
                    units_sold = available
                
                row["Units Sold"] = units_sold
                row["Closing Inventory"] = available - units_sold
                current_inventory = row["Closing Inventory"]

    # Flatten and sort by date, then location, then product
    all_new_rows = []
    for k, group in grouped.items():
        all_new_rows.extend(group)

    all_new_rows.sort(key=lambda x: (x["Date"], x["Location"], x["Product"]))

    with open(OUTPUT, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
        writer.writeheader()
        for row in all_new_rows:
            writer.writerow(row)
    print(f"Successfully processed {len(all_new_rows)} rows and saved to {OUTPUT}")

if __name__ == "__main__":
    main()
