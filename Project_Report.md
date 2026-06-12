# Project Report: E-Commerce Sales Data Analytics Dashboard

**Author**: Data Analyst Candidate  
**Tools**: Python (Pandas, NumPy, Matplotlib, Seaborn), Power BI Desktop, DAX, Power Query  
**Dataset**: E-Commerce Sales Dataset (5,197 records)

---

## 1. Executive Summary
This project presents an end-to-end data analytics solution that transforms raw, messy e-commerce sales transactions into actionable business insights. By combining the data manipulation and statistical capabilities of Python with the interactive visualization power of Power BI, we established a robust analytics framework. 

Key achievements include:
- Designed a data cleaning pipeline in Python that automatically resolved duplicates, standardized metadata, and imputed missing records using logical business relationships.
- Segmented organic retail transactions from bulk orders to shield strategic trends from outlier skew.
- Discovered a critical discounting threshold (30%) above which average product profitability drops below zero.
- Designed a three-page executive-ready dashboard in Power BI utilizing a Star Schema data model and advanced DAX formulas.

---

## 2. Problem Statement & Objectives
A growing e-commerce retailer wants to monitor performance, analyze geographic and category distribution, track customer segments, and understand the impact of promotional discounts on net profit. 

The primary objectives are:
1.  **Ingest and Clean Raw Data**: Build a repeatable data-cleaning script to handle typical structural errors, missing records, and duplicate entries.
2.  **Conduct Exploratory Data Analysis (EDA)**: Use statistical plots to map sales trends, identify top-performing product categories, examine regional profiles, and analyze customer behavior.
3.  **Optimize Pricing & Discount Policies**: Quantify the relationship between promotional discount levels and net profitability to stop margin erosion.
4.  **Deliver Interactive BI Dashboards**: Build a centralized, user-friendly dashboard in Power BI for executive and operational tracking.

---

## 3. Data Cleaning & Preprocessing (Python)
The raw sales dataset (`raw_sales_data.csv`) contained 5,225 records with several intentional data quality issues to simulate real-world data collection. The cleaning process was executed in [data_analysis.py](file:///Users/ayshathrifna/Documents/E-Commerce%20Sales%20Analytics%20Dashboard/data_analysis.py) and achieved the following:

*   **Deduplication**: Identified and removed **28 exact duplicate rows**, reducing the dataset size to 5,197 unique rows.
*   **Structural Standardization**: 
    *   Stripped leading and trailing whitespace from the `Region`, `Product Category`, and `Date` fields.
    *   Enforced Title Case (e.g. `EAST` / `east` -> `East`) to ensure accurate aggregation.
*   **Logical Data Imputation**:
    *   **Customer Name & Segment**: 11 missing customer records were resolved by cross-referencing their `Order ID` against matching transactions within the same order (since orders contain multiple line items that share customer details). The remaining 4 unresolvable nulls were filled with "Unknown Customer".
    *   **Quantity**: 10 missing quantity records were imputed. We calculated the median unit price of each product across non-null transactions, then divided the transaction `Sales` by the `Unit Price * (1 - Discount)` to reverse-engineer the integer quantity.
    *   **Profit**: 12 missing profit records were imputed by calculating the median profit margin of the respective `Product Sub-Category` and multiplying it by the transaction `Sales`.
*   **Outlier Treatment**: Bulk orders with quantities of 150 (which represent wholesale commercial clients) were flagged under a new column `Order Type` as **"Bulk"**, while normal transactions (quantity <= 20) were flagged as **"Retail"**. This allows stakeholders to filter out bulk orders during standard trend analysis so that bulk-purchase volume doesn't distort daily retail patterns.
*   **Date Standardization**: Parsed mixed date formats (e.g., `YYYY-MM-DD` and `DD/MM/YYYY`) into a single uniform datetime column.

---

## 4. Exploratory Data Analysis (EDA) & Insights
Six high-resolution visualizations were generated to analyze different aspects of the business. 

### A. Monthly Sales & Profit Trends
![Monthly Sales Trend](visualizations/monthly_sales_trend.png)
*   **Observation**: Retail sales exhibit clear seasonal patterns. Notable spikes occur in August/September (coinciding with back-to-school purchasing for office supplies and student laptops) and November/December (Q4 holiday shopping season).
*   **Insight**: Profits track sales closely during the year, but margins are tighter during Q4, indicating that holiday sales volumes are heavily discount-driven.

### B. Product Category Performance
![Category Performance](visualizations/category_performance.png)
*   **Observation**: **Electronics** leads the company in total revenue, driven by high-ticket items like laptops and smartphones. However, **Office Supplies** demonstrates the highest profit-to-sales ratio (margin). **Furniture** brings in solid revenue, but yields very thin profit margins.
*   **Insight**: The high shipping and overhead costs associated with large Furniture items (Chairs, Tables) eat into profitability, while small Office Supplies (Binders, Art supplies) have a high retail markup and low shipping overhead.

### C. Regional Performance
![Regional Analysis](visualizations/regional_analysis.png)
*   **Observation**: The **West** and **East** regions are the primary revenue drivers, followed by the **Central** and **South** regions.
*   **Insight**: Marketing and distribution networks in the West and East are highly mature, whereas the Central and South regions present expansion opportunities.

### D. Top 10 Best-Selling Products
![Top Products](visualizations/top_products.png)
*   **Observation**: Premium laptops (Lenovo ThinkPad X1, Dell XPS 13, MacBook Air) and flagship smartphones (iPhone 15, Samsung S24) represent the top revenue-generating items.
*   **Insight**: The business is highly dependent on a few high-value technology products for its cash flow.

### E. Discount Rate vs. Profit Margin %
![Discount vs Profitability](visualizations/discount_vs_profitability.png)
*   **Observation**: There is a clear, steep negative correlation between discount rates and average profit margins. Transactions with 0% to 10% discounts maintain healthy margins (20% to 50%). At a **30% discount**, average profit margins drop to approximately **-5%**. At a **50% discount**, the margin plunges to **-25%**.
*   **Insight**: Discounts are acting as loss-leaders. Excessive promotional discounting is eroding profitability.

### F. Segment Contribution
![Customer Segments](visualizations/customer_segments.png)
*   **Observation**: The **Consumer** segment represents the largest customer group (approx. 50%), followed by **Corporate** (30%) and **Home Office** (20%).
*   **Insight**: Marketing strategies should remain consumer-centric while developing tailored bulk-purchasing contracts for corporate accounts.

---

## 5. Power BI Dashboard Architecture
To transition from static Python analysis to dynamic corporate reporting, a Power BI data model was designed:

```mermaid
classDiagram
    class Calendar {
        Date (Key)
        Year
        Month Number
        Month Name
        Quarter
        Year-Month
        Day of Week
    }
    class cleaned_sales_data {
        Order ID
        Date (FK)
        Customer Name
        Segment
        Region
        Product Category
        Product Sub-Category
        Product Name
        Quantity
        Discount
        Sales
        Profit
        Order Type
    }
    Calendar "1" --> "*" cleaned_sales_data : Date relationship
```

### Key DAX Measures
- **Revenue tracking**: `Total Sales = SUM(cleaned_sales_data[Sales])`
- **Margin tracking**: `Profit Margin = DIVIDE(SUM(cleaned_sales_data[Profit]), [Total Sales], 0)`
- **Growth tracking (YoY)**: 
  `YoY Sales Growth = DIVIDE([Total Sales] - CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Calendar'[Date])), CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Calendar'[Date])), 0)`

---

## 6. Strategic Business Recommendations
Based on the data cleaning and EDA findings, the following actions are recommended to corporate stakeholders:

1.  **Revise Discount Policy**: 
    *   *Finding*: Discounts of 30% or more yield negative margins.
    *   *Action*: Cap standard retail promotional discounts at **20%**. Establish an approval matrix for sales representatives before they can apply 30%+ clearance discounts.
2.  **Optimize Furniture Logistics**:
    *   *Finding*: Furniture drives solid revenue but suffers from low margins (10-15%).
    *   *Action*: Audit the logistics and shipping partners for Furniture. Consider transition models like regional warehousing or customer-paid delivery for heavy items.
3.  **Focus Marketing on High-Margin Categories**:
    *   *Finding*: Office Supplies have excellent margins (50%+), while Electronics has high volume.
    *   *Action*: Create bundle promotions (e.g., buy a Laptop and receive a pack of paper and binders at a discount) to shift inventory toward high-margin accessories and supplies.
4.  **Differentiate Bulk and Retail Channels**:
    *   *Finding*: Large-volume commercial orders (flagged as "Bulk") skew regular performance reporting.
    *   *Action*: Establish a separate B2B corporate sales channel with fixed bulk contract pricing, keeping it isolated from standard retail marketing budgets.
