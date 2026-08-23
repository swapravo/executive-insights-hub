import csv

def get_unique_products(csv_file):
    unique_products = set()
    try:
        with open(csv_file, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                product = row.get('Product')
                if product:
                    unique_products.add(product)
    except FileNotFoundError:
        print(f"Error: The file {csv_file} was not found.")
        return []
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

    return sorted(list(unique_products))

if __name__ == "__main__":
    dataset_path = "freshbite_foods_demand_forecasting_2025.csv"
    products = get_unique_products(dataset_path)
    
    if products:
        print(f"Found {len(products)} unique products:")
        for product in products:
            print(f"- {product}")
    else:
        print("No products found or an error occurred.")
