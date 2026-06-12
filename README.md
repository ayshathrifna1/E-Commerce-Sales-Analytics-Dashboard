# Sales Data Analytics Dashboard (Python & Power BI)

An end-to-end data analytics project that demonstrates data generation, cleaning, exploratory data analysis (EDA), and interactive dashboard design. This project utilizes a mock e-commerce dataset of 5,000+ orders to uncover actionable business insights regarding sales trends, regional distribution, and profitability.

---

## Project Folder Structure
```text
├── data_generator.py           # Python script to generate realistic, multi-seasonal raw sales data
├── data_analysis.py            # Python script to clean data, impute nulls, and export EDA plots
├── raw_sales_data.csv          # Generated raw dataset (5,225 records with duplicates and missing values)
├── cleaned_sales_data.csv      # Preprocessed clean dataset ready for Power BI
├── cleaning_summary.txt        # Automated log summary of the data cleaning steps
├── python-portable/            # Self-contained portable Python environment (no system install needed)
├── visualizations/             # Folder containing EDA charts exported by Python
│   ├── monthly_sales_trend.png
│   ├── category_performance.png
│   ├── regional_analysis.png
│   ├── top_products.png
│   ├── discount_vs_profitability.png
│   └── customer_segments.png
├── Power_BI_Dashboard_Design.md # Detailed blueprint for creating the Power BI dashboard
├── Project_Report.md           # Business report summarizing findings, methodology, and recommendations
└── resume_description.md       # Tailored project block to include on your resume
```

---

## Steps to Run the Project (For Freshers)

This project has been set up with a **portable Python** environment inside the `python-portable` directory. You do not need to install Python, configure command-line tools, or have administrator access to run these files.

### 1. Run the Data Generator
To regenerate the raw e-commerce dataset (adds duplicates, casing errors, missing fields, and bulk purchase outliers):
```bash
./python-portable/python/bin/python3 data_generator.py
```
This generates `raw_sales_data.csv` in the root folder.

### 2. Run the Data Cleaning & EDA Script
To process the raw data and produce visualizations:
```bash
./python-portable/python/bin/python3 data_analysis.py
```
This script will:
- Deduplicate exactly identical rows.
- Handle structural issues (strip spaces, enforce proper casing).
- Impute missing values logically (e.g. resolve null `Customer Names` using matching `Order IDs`).
- Group and isolate large-volume outliers (`Order Type`: Bulk).
- Output the clean dataset `cleaned_sales_data.csv`.
- Save 6 high-resolution plots to the `visualizations/` folder.

---

## Dataset Fields
The generated dataset contains:
- **Order ID**: Unique transaction code (shares the same ID for multi-item orders).
- **Date**: Transaction date (covers a 2-year range: 2024-2025).
- **Customer Name**: Unique customer name (out of a pool of 300 customers to allow behavioral tracking).
- **Segment**: Consumer, Corporate, or Home Office.
- **Region**: East, West, Central, or South.
- **Product Category**: Electronics, Furniture, or Office Supplies.
- **Product Sub-Category**: Specific product divisions (e.g. Phones, Laptops, Chairs).
- **Product Name**: Specific product labels (e.g. iPhone 15, Standing Desk).
- **Quantity**: Amount purchased.
- **Discount**: Discount percentage applied (0% up to 50%).
- **Sales**: Net transaction revenue (Quantity * Unit Price * (1 - Discount)).
- **Profit**: Net margin earned.
- **Order Type**: Flagged as `Retail` or `Bulk` (outliers with quantity > 20).

---

## Power BI Integration
To build the interactive dashboard, follow the instructions in the [Power BI Dashboard Design Guide](file:///Users/ayshathrifna/Documents/E-Commerce%20Sales%20Analytics%20Dashboard/Power_BI_Dashboard_Design.md). 
You will load the `cleaned_sales_data.csv` file, create a Calendar dimensions table using DAX, implement time intelligence measures, and construct a 3-page interactive report styled in a modern dark-slate theme.
