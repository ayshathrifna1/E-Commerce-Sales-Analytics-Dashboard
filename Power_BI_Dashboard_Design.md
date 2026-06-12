# Power BI Dashboard Design Guide

This guide provides a step-by-step blueprint for building the **Sales Data Analytics Dashboard** in Power BI Desktop. Since Power BI is a Windows-based application, this document serves as a detailed UI/UX specification, data model design, and DAX calculations catalog that a fresher can use to reconstruct the dashboard from scratch.

---

## 1. Data Connection & Preparation
1. Open **Power BI Desktop**.
2. Click on **Get Data** > **Text/CSV**.
3. Locate and select the [cleaned_sales_data.csv](file:///Users/ayshathrifna/Documents/E-Commerce%20Sales%20Analytics%20Dashboard/cleaned_sales_data.csv).
4. In the preview window, click on **Transform Data** to open the **Power Query Editor**.
5. **Data Type Verification**:
   - `Order ID` -> **Text**
   - `Date` -> **Date**
   - `Customer Name`, `Segment`, `Region`, `Product Category`, `Product Sub-Category`, `Product Name`, `Order Type` -> **Text**
   - `Quantity`, `Year`, `Month Num` -> **Whole Number**
   - `Sales`, `Profit`, `Discount`, `Profit Margin (%)` -> **Decimal Number**
6. Click **Close & Apply** in the Home ribbon to load the data.

---

## 2. Establishing the Data Model (Star Schema)
To follow data modeling best practices, we will create a dedicated date table (dimension table) and link it to our main sales table (fact table).

### Step 1: Create a Calendar Table in DAX
1. In the **Model view** or **Table view**, click on **New Table** from the Modeling ribbon.
2. Enter the following DAX formula:
   ```dax
   Calendar = 
   ADDCOLUMNS(
       CALENDAR(MIN('cleaned_sales_data'[Date]), MAX('cleaned_sales_data'[Date])),
       "Year", YEAR([Date]),
       "Month Number", MONTH([Date]),
       "Month Name", FORMAT([Date], "MMMM"),
       "Month Short", FORMAT([Date], "MMM"),
       "Quarter", "Q" & FORMAT([Date], "Q"),
       "Year-Month", FORMAT([Date], "YYYY-MM"),
       "Day of Week", FORMAT([Date], "dddd"),
       "Day of Week Num", WEEKDAY([Date])
   )
   ```
3. Mark this table as a Date table: Right-click the **Calendar** table > **Mark as date table** > Select `Date` as the key date column.
4. Select `Month Short` in the fields pane, click **Sort by column** in the column tools ribbon, and select `Month Number`. This prevents months from sorting alphabetically (e.g. April before January).

### Step 2: Configure Relationships
1. Go to the **Model View** (left side panel).
2. Drag `Date` from the **Calendar** table to `Date` in the **cleaned_sales_data** table.
3. This creates a **1-to-many (1:*)** relationship, where `Calendar` is the 1-side and `cleaned_sales_data` is the many-side. The filter direction should be **Single** (Calendar filters Sales).

---

## 3. DAX Measures Catalog
Create a blank table named `_Measures` to store all calculations. (Go to **Enter Data**, name the table `_Measures`, click Load. Then create measures inside it, and delete the default empty column).

### Key Performance Indicators (KPIs)
```dax
Total Sales = SUM(cleaned_sales_data[Sales])
```
```dax
Total Profit = SUM(cleaned_sales_data[Profit])
```
```dax
Total Quantity = SUM(cleaned_sales_data[Quantity])
```
```dax
Total Orders = DISTINCTCOUNT(cleaned_sales_data[Order ID])
```
```dax
Profit Margin = DIVIDE([Total Profit], [Total Sales], 0)
```
```dax
Average Order Value (AOV) = DIVIDE([Total Sales], [Total Orders], 0)
```

### Time Intelligence (Year-over-Year Growth)
```dax
Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Calendar'[Date]))
```
```dax
YoY Sales Growth = DIVIDE([Total Sales] - [Sales LY], [Sales LY], 0)
```
```dax
Profit LY = CALCULATE([Total Profit], SAMEPERIODLASTYEAR('Calendar'[Date]))
```
```dax
YoY Profit Growth = DIVIDE([Total Profit] - [Profit LY], [Profit LY], 0)
```

---

## 4. UI/UX Style Guide (Modern Dark Theme)
To make the dashboard look premium and executive-ready, use the following style rules:

*   **Page Background**: `#0F172A` (Slate Dark)
*   **Visual Background**: `#1E293B` (Navy Dark) with 10% transparency, rounded corners (12px), and a subtle border (`#334155`).
*   **Color Palette**:
    *   **Sales**: `#38BDF8` (Sky Blue)
    *   **Profit**: `#34D399` (Mint Green)
    *   **Text/Labels**: `#F8FAFC` (Off-white)
    *   **Subtitles/KPI Categories**: `#94A3B8` (Muted grey)
    *   **Outliers/Alerts**: `#F87171` (Soft Red)
*   **Typography**: `Segoe UI` or `DIN` (font size: 10pt for labels, 12pt for axes titles, 16pt for visual titles, 24pt for KPI values).

---

## 5. Dashboard Page Layouts

### Page 1: Executive Sales Overview
*Goal: Provide senior stakeholders with a high-level view of sales performance, regional contribution, and product trends.*

1.  **Top Header Banner**:
    *   Title: "Sales Data Analytics Dashboard" (Left-aligned, 18pt bold, color: `#F8FAFC`).
    *   Subtitle: "Executive Overview (2024-2025)" (Left-aligned, 10pt, color: `#94A3B8`).
    *   Add a live Date Range Slicer in the top-right corner.
2.  **Slicer Pane (Left Column or Top Row)**:
    *   `Calendar[Year]` (Dropdown)
    *   `cleaned_sales_data[Region]` (Horizontal tile slicer)
    *   `cleaned_sales_data[Order Type]` (Standard vs Bulk)
3.  **KPI Cards (Top Row, 4 Columns)**:
    *   **Card 1**: `[Total Sales]` (Display: `$#,##0`, Subtext: `[YoY Sales Growth]` formatted as percentage with indicator arrows: `▲ 12.4%` or `▼ -2.1%`).
    *   **Card 2**: `[Total Profit]` (Display: `$#,##0`, Subtext: `[YoY Profit Growth]`).
    *   **Card 3**: `[Profit Margin]` (Display: `0.0%`).
    *   **Card 4**: `[Total Orders]` (Display: `#,##0`).
4.  **Sales & Profit Trend (Line & Clustered Column Chart - Main Visual)**:
    *   X-axis: `Calendar[Year-Month]`
    *   Column Values: `[Total Sales]` (Sky blue columns)
    *   Line Values: `[Total Profit]` (Mint green line, secondary Y-axis)
    *   Title: "Monthly Sales and Profit Trend Analysis"
5.  **Regional Sales Map (Map or Filled Map)**:
    *   Location: `cleaned_sales_data[Region]`
    *   Bubble Size: `[Total Sales]`
    *   Colors: Hex `#38BDF8`
    *   Title: "Sales Distribution by Region"
6.  **Sales Contribution by Customer Segment (Donut Chart)**:
    *   Legend: `cleaned_sales_data[Segment]`
    *   Values: `[Total Sales]`
    *   Data Labels: "Category, percent of total"
    *   Title: "Segment Share of Revenue"

---

### Page 2: Product & Customer Insights
*Goal: Drill down into product performance, category profitability, and customer concentration.*

1.  **Top Header Banner**:
    *   Title: "Product & Customer Performance Analysis"
2.  **Product Category Performance (Grouped Bar Chart)**:
    *   Y-axis: `cleaned_sales_data[Product Category]`
    *   X-axis: `[Total Sales]`, `[Total Profit]`
    *   Colors: Sales (`#38BDF8`), Profit (`#34D399`)
    *   Title: "Sales vs Profitability by Category"
3.  **Top 10 Selling Products (Horizontal Bar Chart)**:
    *   Y-axis: `cleaned_sales_data[Product Name]`
    *   X-axis: `[Total Sales]`
    *   Filter: Add a **Top N filter** on `Product Name` in the Filter Pane. Set Show items = **Top**, Value = **10**, and By value = `[Total Sales]`.
    *   Title: "Top 10 Best-Selling Products"
4.  **Customer Performance Grid (Table Visual)**:
    *   Columns: `Customer Name`, `Segment`, `Total Sales`, `Total Profit`, `Profit Margin`, `Total Orders`.
    *   Sorting: Click `Total Sales` column header to sort descending.
    *   Conditional Formatting: Add soft green data bars to `Profit Margin` to highlight highly profitable clients.
    *   Title: "Top Customer Accounts"

---

### Page 3: Profitability & Clearance Dashboard
*Goal: Examine where margins are eroding, analyze the effect of discounts, and review bulk order behavior.*

1.  **Top Header Banner**:
    *   Title: "Profitability & Discount Analytics"
2.  **Discount Impact Analysis (Scatter Chart or Line Chart)**:
    *   X-axis: `cleaned_sales_data[Discount]` (Format as `0%`, `10%`, `20%`, `30%`, `50%`)
    *   Y-axis: `[Profit Margin]`
    *   Title: "Profit Margin % vs. Discount Rate"
    *   *Insight: Highlights that margins turn negative when discounts exceed 30%.*
3.  **Category Profitability Matrix (Matrix Visual)**:
    *   Rows: `Product Category` (Expandable to `Product Sub-Category`)
    *   Columns: None
    *   Values: `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`
    *   Conditional Formatting: Apply **Background Color Scales** on the `Profit Margin` field (Color Scale: Red-to-Yellow-to-Green, midpoint 0%).
    *   Title: "Detailed Product Category Profit Matrix"
4.  **Bulk vs. Retail Sales Impact (Clustered Column Chart)**:
    *   X-axis: `cleaned_sales_data[Order Type]` (Bulk vs Retail)
    *   Y-axis: `[Total Sales]`, `[Total Profit]`
    *   Title: "Bulk vs Retail Volume and Profit Contribution"
    *   *Insight: Shows that while bulk orders drive massive volume (outliers), they operate on a thin margin.*

---

## 6. Interactive Features
*   **Tooltip Page**: Create a custom Tooltip Page containing a small column chart of sub-category sales and bind it to the main Regional Sales map, allowing users to hover over a region and instantly see its sub-category breakdown.
*   **Drill-through**: Enable drill-through on the `Product Category` bar chart, redirecting the user to a detailed product table of that category.
*   **Reset Filters Button**: Insert a Button > Select **Action** > **Bookmark** > Bind to a bookmark that resets all slicers to their default state.
