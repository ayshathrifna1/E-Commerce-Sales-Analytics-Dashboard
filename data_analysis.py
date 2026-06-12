import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set plotting style for professional look
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.size': 12,
    'axes.labelsize': 14,
    'axes.titlesize': 16,
    'xtick.labelsize': 11,
    'ytick.labelsize': 11,
    'figure.titlesize': 18
})

def clean_and_preprocess():
    print("Starting Data Cleaning and Preprocessing...")
    
    # Check if raw data exists
    raw_path = "raw_sales_data.csv"
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw data file not found at {raw_path}")
        
    df = pd.read_csv(raw_path)
    initial_shape = df.shape
    print(f"Initial dataset shape: {initial_shape}")
    
    cleaning_summary = []
    cleaning_summary.append(f"Initial shape: {initial_shape[0]} rows, {initial_shape[1]} columns")
    
    # 1. Handle Duplicates
    duplicate_count = df.duplicated().sum()
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Removed {duplicate_count} exact duplicate rows.")
    cleaning_summary.append(f"Duplicates removed: {duplicate_count}")
    
    # 2. Standardize Date Formatting
    # Strip spaces
    df["Date"] = df["Date"].astype(str).str.strip()
    
    # Parse mixed formats (YYYY-MM-DD and DD/MM/YYYY)
    # mixed format is handled automatically by pandas with format='mixed'
    df["Date"] = pd.to_datetime(df["Date"], format="mixed")
    print("Standardized 'Date' column to datetime format.")
    
    # 3. Clean Casing and Whitespace in Categorical Columns
    # Region
    df["Region"] = df["Region"].astype(str).str.strip().str.title()
    print("Standardized 'Region' column casing and stripped spaces.")
    
    # Product Category
    df["Product Category"] = df["Product Category"].astype(str).str.strip().str.title()
    print("Standardized 'Product Category' column casing.")
    
    # 4. Impute Missing Values (Logical Cross-referencing)
    
    # A. Impute Customer Name using Order ID
    # Multiple items in the same order share the same Order ID and Customer Name.
    null_cust_count = df["Customer Name"].isnull().sum()
    if null_cust_count > 0:
        # Create a mapping of Order ID to Customer Name and Segment from non-null rows
        cust_mapping = df.dropna(subset=["Customer Name"]).drop_duplicates(subset=["Order ID"]).set_index("Order ID")[["Customer Name", "Segment"]].to_dict("index")
        
        for idx, row in df[df["Customer Name"].isnull()].iterrows():
            order_id = row["Order ID"]
            if order_id in cust_mapping:
                df.loc[idx, "Customer Name"] = cust_mapping[order_id]["Customer Name"]
                df.loc[idx, "Segment"] = cust_mapping[order_id]["Segment"]
                
        remaining_nulls = df["Customer Name"].isnull().sum()
        print(f"Imputed Customer Names: {null_cust_count - remaining_nulls} resolved using Order ID. Remaining nulls: {remaining_nulls}")
        cleaning_summary.append(f"Customer Name nulls resolved: {null_cust_count - remaining_nulls} (Remaining: {remaining_nulls})")
        
        # If there are any remaining nulls, fill with "Unknown Customer"
        if remaining_nulls > 0:
            df["Customer Name"] = df["Customer Name"].fillna("Unknown Customer")
            df["Segment"] = df["Segment"].fillna("Consumer")
            
    # B. Impute Quantity
    # We can infer quantity by dividing Sales by the Unit Price * (1 - Discount).
    # First, let's establish the unit price for each product.
    null_qty_count = df["Quantity"].isnull().sum()
    if null_qty_count > 0:
        # We need to find the unit price of each product name.
        # Unit Price = Sales / (Quantity * (1 - Discount))
        # Let's compute unit prices for all valid rows first
        valid_rows = df.dropna(subset=["Quantity"])
        valid_rows = valid_rows[valid_rows["Quantity"] > 0]
        
        # Calculate base unit price from rows with 0 discount if possible, otherwise resolve using sales/quantity/(1-discount)
        unit_prices = {}
        for prod_name, group in valid_rows.groupby("Product Name"):
            # Try to get unit price from a row with 0 discount to avoid rounding errors
            zero_disc = group[group["Sales"] > 0] # fallback
            if not zero_disc.empty:
                # Calculate price: Sales / (Quantity * (1 - Discount))
                prices = zero_disc["Sales"] / (zero_disc["Quantity"] * (1.0 - zero_disc.get("Discount", 0.0)))
                unit_prices[prod_name] = prices.median()
            else:
                unit_prices[prod_name] = 10.0 # safety default
                
        # Now impute Quantity = Sales / (Unit Price * (1 - Discount))
        for idx, row in df[df["Quantity"].isnull()].iterrows():
            prod_name = row["Product Name"]
            sales = row["Sales"]
            # default to 0 discount if column not found, but it is in our generator
            discount = row.get("Discount", 0.0)
            
            unit_price = unit_prices.get(prod_name, 20.0) # default if product not found
            inferred_qty = sales / (unit_price * (1.0 - discount))
            # Round to nearest integer (Quantity must be integer)
            df.loc[idx, "Quantity"] = max(1, int(round(inferred_qty)))
            
        print(f"Imputed {null_qty_count} missing Quantity values using product unit prices.")
        cleaning_summary.append(f"Quantity nulls imputed: {null_qty_count}")

    # C. Impute Profit
    # Profit = Sales * Profit Margin.
    # We can calculate the median profit margin for each Product Sub-Category and impute profit.
    null_profit_count = df["Profit"].isnull().sum()
    if null_profit_count > 0:
        # Calculate median margin for each product name or sub-category
        # Margin = Profit / Sales
        valid_profit = df.dropna(subset=["Profit"])
        valid_profit = valid_profit[valid_profit["Sales"] > 0]
        
        margins = {}
        for subcat, group in valid_profit.groupby("Product Sub-Category"):
            group_margins = group["Profit"] / group["Sales"]
            margins[subcat] = group_margins.median()
            
        for idx, row in df[df["Profit"].isnull()].iterrows():
            subcat = row["Product Sub-Category"]
            sales = row["Sales"]
            margin = margins.get(subcat, 0.2) # fallback margin 20%
            df.loc[idx, "Profit"] = round(sales * margin, 2)
            
        print(f"Imputed {null_profit_count} missing Profit values using Sub-Category median margins.")
        cleaning_summary.append(f"Profit nulls imputed: {null_profit_count}")
        
    # 5. Outlier Detection and Treatment
    # We have bulk orders with very high Quantity (e.g. 150).
    # Let's identify these. Standard orders have quantity <= 15.
    # Instead of deleting them, we will create an "Order Type" flag: 'Retail' vs 'Bulk'.
    # This preserves the data but allows the dashboard to filter out bulk outliers if needed.
    df["Order Type"] = np.where(df["Quantity"] > 20, "Bulk", "Retail")
    bulk_count = (df["Order Type"] == "Bulk").sum()
    print(f"Identified {bulk_count} bulk orders (Quantity > 20) and flagged them in 'Order Type'.")
    cleaning_summary.append(f"Bulk order outliers flagged: {bulk_count}")
    
    # 6. Add Auxiliary Columns for Analysis
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    df["Month Name"] = df["Date"].dt.strftime("%B")
    df["Month Num"] = df["Date"].dt.month
    df["Profit Margin (%)"] = round((df["Profit"] / df["Sales"]) * 100, 2)
    # If sales is 0, margin is 0
    df.loc[df["Sales"] == 0, "Profit Margin (%)"] = 0
    
    # Final check on null values
    print("Checking remaining null values:")
    print(df.isnull().sum())
    
    final_shape = df.shape
    print(f"Cleaned dataset shape: {final_shape}")
    cleaning_summary.append(f"Final shape: {final_shape[0]} rows, {final_shape[1]} columns")
    
    # Export cleaned dataset
    cleaned_path = "cleaned_sales_data.csv"
    df.to_csv(cleaned_path, index=False)
    print(f"Cleaned dataset saved to: {os.path.abspath(cleaned_path)}")
    
    # Save cleaning log summary
    with open("cleaning_summary.txt", "w") as f:
        f.write("\n".join(cleaning_summary))
        
    return df

def generate_eda_visuals(df):
    print("Generating EDA Visualizations...")
    
    # Create directory for visuals if it doesn't exist
    os.makedirs("visualizations", exist_ok=True)
    
    # 1. Monthly Sales & Profit Trends (Line Chart)
    plt.figure(figsize=(12, 6))
    # Filter out bulk orders for trend line to see organic business growth
    trend_df = df[df["Order Type"] == "Retail"].groupby("Month")[["Sales", "Profit"]].sum().reset_index()
    
    plt.plot(trend_df["Month"], trend_df["Sales"], marker='o', linewidth=2.5, color='#1f77b4', label='Sales')
    plt.plot(trend_df["Month"], trend_df["Profit"], marker='s', linewidth=2.0, color='#2ca02c', label='Profit')
    
    plt.title("Monthly Sales and Profit Trends (Retail Orders, 2024-2025)", pad=15)
    plt.xlabel("Month", labelpad=10)
    plt.ylabel("Amount ($)", labelpad=10)
    plt.xticks(rotation=45)
    plt.legend(frameon=True, facecolor='white', edgecolor='none')
    plt.tight_layout()
    plt.savefig("visualizations/monthly_sales_trend.png", dpi=300)
    plt.close()
    print("Generated: visualizations/monthly_sales_trend.png")
    
    # 2. Product Category Performance (Sales vs Profit)
    plt.figure(figsize=(10, 6))
    cat_df = df.groupby("Product Category")[["Sales", "Profit"]].sum().reset_index()
    # Melt the dataframe for seaborn barplot
    cat_melted = pd.melt(cat_df, id_vars=["Product Category"], value_vars=["Sales", "Profit"],
                          var_name="Metric", value_name="Amount")
    
    sns.barplot(data=cat_melted, x="Product Category", y="Amount", hue="Metric", palette=["#2b5c8f", "#72b043"])
    plt.title("Sales vs Profit by Product Category", pad=15)
    plt.xlabel("Category")
    plt.ylabel("Total Amount ($)")
    plt.tight_layout()
    plt.savefig("visualizations/category_performance.png", dpi=300)
    plt.close()
    print("Generated: visualizations/category_performance.png")
    
    # 3. Regional Analysis (Sales by Region)
    plt.figure(figsize=(8, 6))
    region_df = df.groupby("Region")["Sales"].sum().sort_values(ascending=False).reset_index()
    
    colors = ["#1a365d", "#2b6cb0", "#4299e1", "#63b3ed"]
    sns.barplot(data=region_df, x="Region", y="Sales", palette=colors, hue="Region", legend=False)
    plt.title("Total Sales by Region", pad=15)
    plt.xlabel("Region")
    plt.ylabel("Sales ($)")
    plt.tight_layout()
    plt.savefig("visualizations/regional_analysis.png", dpi=300)
    plt.close()
    print("Generated: visualizations/regional_analysis.png")
    
    # 4. Top 10 Selling Products (Horizontal Bar Chart)
    plt.figure(figsize=(12, 6))
    top_prod = df.groupby("Product Name")["Sales"].sum().sort_values(ascending=False).head(10).reset_index()
    
    sns.barplot(data=top_prod, x="Sales", y="Product Name", palette="viridis", hue="Product Name", legend=False)
    plt.title("Top 10 Products by Total Sales", pad=15)
    plt.xlabel("Total Sales ($)")
    plt.ylabel("Product Name")
    plt.tight_layout()
    plt.savefig("visualizations/top_products.png", dpi=300)
    plt.close()
    print("Generated: visualizations/top_products.png")
    
    # 5. Discount vs Profit Margin Analysis (How discounts affect profitability)
    plt.figure(figsize=(10, 6))
    # We group by Discount and calculate mean profit margin (%)
    discount_perf = df.groupby("Discount")["Profit Margin (%)"].mean().reset_index()
    
    sns.lineplot(data=discount_perf, x="Discount", y="Profit Margin (%)", marker='o', color='#d9534f', linewidth=2.5)
    plt.axhline(0, color='gray', linestyle='--')
    plt.title("Impact of Discount Rate on Average Profit Margin (%)", pad=15)
    plt.xlabel("Discount Rate (e.g. 0.2 = 20%)")
    plt.ylabel("Average Profit Margin (%)")
    plt.tight_layout()
    plt.savefig("visualizations/discount_vs_profitability.png", dpi=300)
    plt.close()
    print("Generated: visualizations/discount_vs_profitability.png")
    
    # 6. Customer Segment Distribution (Donut Chart)
    plt.figure(figsize=(8, 8))
    segment_df = df.groupby("Segment")["Sales"].sum().reset_index()
    
    colors = ["#2b5c8f", "#4ea8de", "#90e0ef"]
    plt.pie(segment_df["Sales"], labels=segment_df["Segment"], autopct='%1.1f%%', startangle=90, 
            colors=colors, wedgeprops=dict(width=0.4, edgecolor='w'))
    
    plt.title("Sales Contribution by Customer Segment", pad=15)
    plt.tight_layout()
    plt.savefig("visualizations/customer_segments.png", dpi=300)
    plt.close()
    print("Generated: visualizations/customer_segments.png")
    
    print("All visualizations successfully generated in 'visualizations/' folder.")

if __name__ == "__main__":
    cleaned_df = clean_and_preprocess()
    generate_eda_visuals(cleaned_df)
