import os
import random
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_raw_data(num_records=5200):
    print("Generating raw sales dataset...")
    
    # 1. Customer Names and Segments
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", 
                   "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
                   "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa",
                   "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", 
                  "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", 
                  "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", 
                  "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker"]
    
    customers = []
    for _ in range(300): # Create 300 unique customers
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        segment = random.choice(["Consumer", "Corporate", "Home Office"])
        customers.append((name, segment))
    
    # 2. Product Catalog: Category -> Sub-Category -> Products (with base prices and margins)
    catalog = {
        "Electronics": {
            "Phones": [
                ("iPhone 15", 999.99, 0.30),
                ("Samsung Galaxy S24", 899.99, 0.28),
                ("Google Pixel 8", 699.99, 0.25),
                ("OnePlus 12", 799.99, 0.27)
            ],
            "Laptops": [
                ("MacBook Air M3", 1099.99, 0.35),
                ("Dell XPS 13", 1199.99, 0.32),
                ("Lenovo ThinkPad X1", 1299.99, 0.30),
                ("HP Spectre x360", 1049.99, 0.31)
            ],
            "Accessories": [
                ("Bluetooth Headphones", 89.99, 0.50),
                ("Wireless Mouse", 29.99, 0.55),
                ("Mechanical Keyboard", 119.99, 0.45),
                ("USB-C Hub", 39.99, 0.60)
            ]
        },
        "Furniture": {
            "Chairs": [
                ("Ergonomic Office Chair", 249.99, 0.20),
                ("Gaming Chair", 199.99, 0.18),
                ("Mesh Task Chair", 129.99, 0.15)
            ],
            "Tables": [
                ("Standing Desk", 399.99, 0.15),
                ("Wooden Dining Table", 599.99, 0.12),
                ("Glass Coffee Table", 149.99, 0.14)
            ],
            "Bookcases": [
                ("5-Shelf Bookcase", 119.99, 0.18),
                ("3-Shelf Bookcase", 79.99, 0.15),
                ("Ladder Shelf", 89.99, 0.16)
            ]
        },
        "Office Supplies": {
            "Paper": [
                ("Multipurpose Copy Paper", 14.99, 0.50),
                ("Notebook 3-Pack", 9.99, 0.55),
                ("Sticky Notes Cube", 5.99, 0.60)
            ],
            "Art": [
                ("Fine Tip Markers 24-Pack", 19.99, 0.45),
                ("Gel Pens 12-Pack", 12.99, 0.50),
                ("Colored Pencils", 8.99, 0.48)
            ],
            "Binders": [
                ("3-Ring Binder 2-Inch", 7.99, 0.55),
                ("Expanding File Folder", 11.99, 0.52),
                ("Sheet Protectors 100-Pack", 6.99, 0.58)
            ]
        }
    }
    
    # Regions and regional preferences
    regions = ["East", "West", "Central", "South"]
    
    # 3. Generate raw records
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    date_range_days = (end_date - start_date).days
    
    records = []
    
    # To generate realistic Order IDs, multiple records can share the same Order ID (multiple items per order)
    current_order_num = 100000
    
    i = 0
    while len(records) < num_records:
        # Generate an order date with Q4 and back-to-school seasonality
        day_offset = random.randint(0, date_range_days)
        order_date = start_date + timedelta(days=day_offset)
        
        # Seasonality factors: Q4 (Nov, Dec) has higher sales volume
        month = order_date.month
        seasonality_prob = 0.5
        if month in [11, 12]:
            seasonality_prob = 0.85  # Higher chance of order
        elif month in [8, 9]:
            seasonality_prob = 0.70  # Higher chance (back to school)
            
        if random.random() > seasonality_prob:
            continue
            
        # Determine how many items are in this order (1 to 4)
        num_items = random.choices([1, 2, 3, 4], weights=[0.55, 0.25, 0.15, 0.05])[0]
        
        # Pick customer, region for the whole order
        cust_name, cust_segment = random.choice(customers)
        region = random.choice(regions)
        
        # Format Order ID
        order_id = f"CA-{order_date.year}-{current_order_num}"
        current_order_num += 1
        
        for item_idx in range(num_items):
            category = random.choice(list(catalog.keys()))
            sub_category = random.choice(list(catalog[category].keys()))
            product_tuple = random.choice(catalog[category][sub_category])
            
            prod_name, unit_price, margin = product_tuple
            
            # Determine quantity: office supplies tend to be higher quantities
            if category == "Office Supplies":
                quantity = random.choices([1, 2, 3, 4, 5, 8, 10], weights=[0.20, 0.25, 0.20, 0.15, 0.10, 0.07, 0.03])[0]
            elif category == "Electronics":
                quantity = random.choices([1, 2, 3], weights=[0.80, 0.15, 0.05])[0]
            else: # Furniture
                quantity = random.choices([1, 2, 3, 4], weights=[0.60, 0.25, 0.10, 0.05])[0]
                
            # Determine discount
            discount = random.choices([0.0, 0.1, 0.2, 0.3, 0.5], weights=[0.65, 0.15, 0.10, 0.07, 0.03])[0]
            
            # Calculate Sales
            sales = quantity * unit_price * (1.0 - discount)
            
            # Calculate Profit
            # If discount is high, profit margin drops significantly or becomes negative
            actual_margin = margin - (discount * 1.1) 
            profit = sales * actual_margin
            
            # Round off to 2 decimal places
            sales = round(sales, 2)
            profit = round(profit, 2)
            
            records.append({
                "Order ID": order_id,
                "Date": order_date.strftime("%Y-%m-%d"),
                "Customer Name": cust_name,
                "Segment": cust_segment,
                "Region": region,
                "Product Category": category,
                "Product Sub-Category": sub_category,
                "Product Name": prod_name,
                "Quantity": quantity,
                "Discount": discount,
                "Sales": sales,
                "Profit": profit
            })
            
            if len(records) >= num_records:
                break
                
    df = pd.DataFrame(records)
    
    # --- Introduce "Dirty Data" for Cleaning Practice ---
    print("Introducing dirty data for cleaning practice...")
    
    # 1. Add exact duplicates (~25 rows)
    duplicate_rows = df.sample(25, random_state=42)
    df = pd.concat([df, duplicate_rows], ignore_index=True)
    
    # 2. Inconsistent Region casing (e.g. 'east', 'WEST', 'Central ', 'South')
    def mess_up_region(region):
        r = random.random()
        if r < 0.03:
            return region.lower()
        elif r < 0.06:
            return region.upper()
        elif r < 0.09:
            return f"{region} " # trailing space
        return region
        
    df["Region"] = df["Region"].apply(mess_up_region)
    
    # 3. Inconsistent Category casing
    def mess_up_category(cat):
        r = random.random()
        if r < 0.02:
            return cat.lower()
        elif r < 0.04:
            return cat.upper()
        return cat
        
    df["Product Category"] = df["Product Category"].apply(mess_up_category)
    
    # 4. Introduce Missing values (NaNs)
    # A few null Customer Names
    null_cust_indices = df.sample(15, random_state=42).index
    df.loc[null_cust_indices, "Customer Name"] = np.nan
    
    # A few null Quantities (we will impute these later)
    null_qty_indices = df.sample(10, random_state=100).index
    df.loc[null_qty_indices, "Quantity"] = np.nan
    
    # A few null Profits
    null_profit_indices = df.sample(12, random_state=200).index
    df.loc[null_profit_indices, "Profit"] = np.nan
    
    # 5. Date formatting inconsistencies (some written with extra spaces or different delimiters)
    def mess_up_date(date_str):
        r = random.random()
        if r < 0.02:
            return f" {date_str} " # leading/trailing space
        elif r < 0.01:
            # Change format from YYYY-MM-DD to DD/MM/YYYY
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            return dt.strftime("%d/%m/%Y")
        return date_str
        
    df["Date"] = df["Date"].apply(mess_up_date)
    
    # 6. Outliers: Introduce a couple of bulk orders with extremely high Quantity and Sales
    # We will place them randomly
    outlier_indices = df.sample(5, random_state=500).index
    for idx in outlier_indices:
        df.loc[idx, "Quantity"] = 150 # extremely high quantity
        # recalculate sales based on category base prices
        prod_name = df.loc[idx, "Product Name"]
        # Find product unit price from catalog
        unit_price = 100.0 # fallback
        for cat in catalog:
            for subcat in catalog[cat]:
                for item in catalog[cat][subcat]:
                    if item[0] == prod_name:
                        unit_price = item[1]
                        break
        df.loc[idx, "Sales"] = round(150 * unit_price, 2)
        df.loc[idx, "Profit"] = round(150 * unit_price * 0.1, 2) # small margin for bulk
        
    # Shuffle the dataset to mix duplicates and outliers
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save raw CSV
    output_path = "raw_sales_data.csv"
    df.to_csv(output_path, index=False)
    print(f"Dataset successfully created! Total records: {len(df)}")
    print(f"Raw CSV saved to: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    generate_raw_data()
