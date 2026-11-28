# Power BI Dashboard Guide

> Data is **synthetic**. This guide lets you build the full 3-page dashboard in Power BI Desktop in about 2-3 hours.
> Complete `Data_Model.md` and `DAX_Measures.md` first. When finished, save screenshots into `images/dashboard_screenshots/` using the file names in section 7.

## 1. Global design specification

| Item | Specification |
|---|---|
| Canvas | 16:9, **1280 x 720 px** (Format page -> Canvas settings -> Type: Custom) |
| Theme | `powerbi/theme.json` (View -> Themes -> Browse for themes) |
| Palette | Navy `#1F3A5F` (primary), Teal `#2A9D8F` (positive / profit), Coral `#E76F51` (negative / alerts), Gold `#E9C46A` (highlight), Grey `#8D99AE` (secondary), Page background `#F4F6F8`, Card background `#FFFFFF` |
| Font | Segoe UI; page title 20 pt bold navy; visual titles 12 pt bold; axis and labels 9-10 pt; KPI values 22 pt bold |
| Cards / visuals | White background, 1 px border `#E1E5EA`, 6 px rounded corners, soft shadow on, 8 px padding |
| Layout grid | 16 px outer margin, 8 px gutters; positions below are `x, y, width, height` in pixels |
| Colour rules | Profit and growth: teal when positive, coral when negative (conditional formatting by rules, not by gradient). Never use red/green only; show the number too |
| Header band | Navy rectangle `0,0,1280,52`; title in white: "Sales & Business Performance"; subtitle (10 pt, light grey): "Synthetic data | Completed orders | Amounts in INR" |
| Navigation | Three page-navigation buttons in the header (right side): Executive Overview, Product Analysis, Customers & Regions. Active page button in gold |
| Slicer sync | View -> Sync slicers: Date, Region, Category and Segment slicers sync across all pages |
| Tooltips | Add a Report page tooltip with revenue, profit, margin and orders for line/bar visuals |

## 2. Slicers (identical on every page, y = 60, height 44)

| Slicer | Field | Style | Position (x, w) |
|---|---|---|---|
| Date | `dim_date[Date]` | Between (date range), horizontal slider | 16, 360 |
| Region | `customers[region]` | Dropdown, multi-select | 388, 200 |
| Category | `products[category]` | Dropdown, multi-select | 600, 200 |
| Segment | `customers[segment]` | Dropdown, multi-select | 812, 200 |
| Reset | Bookmark "Clear filters" | Button with reset icon | 1024, 120 |

Page 2 replaces the Segment slicer with `products[sub_category]` (dropdown). Page 3 keeps all four.

## 3. Page 1: Executive Overview

**Business question:** How is the business performing, and where do growth and profit come from?

| ID | Visual | Position (x, y, w, h) | Fields and settings |
|---|---|---|---|
| 1.1-1.8 | **8 KPI cards** | y = 112, h = 84, w = 148, x = 16 + 156 x (0..7) | In order: Total Revenue (millions, 1 decimal), Total Profit (millions), Total Orders, Average Order Value, Profit Margin, Quantity Sold, Return Rate, **Month-over-Month Growth** (title "Monthly Sales Growth"; conditional font colour: teal >= 0, coral < 0). Category label 9 pt grey, value 22 pt bold |
| 1.9 | **Revenue and profit trend** (Line and clustered column chart) | 16, 206, 640, 240 | X: `dim_date[year_month]`; Column: Total Revenue (navy); Line: Total Profit (teal, secondary axis); legend top |
| 1.10 | **Sales by category** (Donut) | 664, 206, 300, 240 | Legend `products[category]`, Values Total Revenue; labels: category + % of total; Technology navy, Furniture teal, Office Supplies gold |
| 1.11 | **Regional performance** (Clustered bar) | 972, 206, 292, 240 | Axis `customers[region]` (sorted by revenue), Values Total Revenue; data labels in millions; tooltip: Profit Margin |
| 1.12 | **Sales comparison** (Clustered column) | 16, 454, 640, 254 | X: `dim_date[month_name]`; Values: Total Revenue and Revenue Previous Year (grey); legend top. Add Revenue YoY Growth to the tooltip |
| 1.13 | **Region x category matrix** | 664, 454, 600, 254 | Rows `customers[region]`; Columns `products[category]`; Values Total Revenue and Profit Margin; conditional formatting on Profit Margin: rules coral < 10%, gold 10-20%, teal > 20% (background) |

**Interactions:** selecting a region in 1.11 filters all other visuals; set 1.9 and 1.12 to **not** cross-filter each other (Format -> Edit interactions) to avoid confusing the time charts.

## 4. Page 2: Product Analysis

**Business question:** Which products and categories earn money, and where do discounts destroy profit?

| ID | Visual | Position (x, y, w, h) | Fields and settings |
|---|---|---|---|
| 2.1 | **Top 10 products by revenue** (Bar) | 16, 112, 420, 300 | Axis `products[product_name]`; Values Total Revenue; **Top N filter**: Top 10 by Total Revenue; navy |
| 2.2 | **10 least profitable products** (Bar) | 444, 112, 420, 300 | Axis `products[product_name]`; Values Total Profit; **Top N filter**: Bottom 10 by Total Profit; conditional colour: coral for negatives |
| 2.3 | **Category and sub-category** (Treemap) | 872, 112, 392, 300 | Group `products[category]`, Details `products[sub_category]`; Values Total Revenue; Tooltips: Profit Margin, Total Profit |
| 2.4 | **Profitability scatter** | 16, 420, 420, 288 | X Total Revenue; Y Profit Margin; Size Quantity Sold; Details `products[sub_category]`; Legend `products[category]`; add a constant line at Y = 0 |
| 2.5 | **Discount vs profit** (Line and clustered column) | 444, 420, 420, 288 | X `order_items[discount_band]`; Columns Total Profit (teal/coral by sign); Line Profit Margin (secondary axis, gold). Shows margin turning negative above 20% discount |
| 2.6 | **Sub-category table** | 872, 420, 392, 288 | Rows `products[sub_category]`; Columns: Total Revenue, Total Profit, Profit Margin, Average Discount; data bars on Total Revenue; conditional font colour on Profit Margin (coral < 0) |

**Optional drill-through:** create a "Product Detail" page (drill-through field `products[product_name]`) with monthly revenue and profit for the selected product.

## 5. Page 3: Customer and Region Analysis

**Business question:** Who are the customers, how do they buy, and which regions deserve investment?

| ID | Visual | Position (x, y, w, h) | Fields and settings |
|---|---|---|---|
| 3.1-3.4 | **4 KPI cards** | y = 112, h = 72, w = 304, x = 16 + 312 x (0..3) | Customer Count, Repeat Customer Rate, Average Order Value, Orders per Customer |
| 3.5 | **Customer segments** (Donut) | 16, 192, 300, 250 | Legend `customers[segment]`, Values Total Revenue; labels with % |
| 3.6 | **Segment behaviour** (Clustered column) | 324, 192, 300, 250 | Axis `customers[segment]`; Values Average Order Value; tooltip: Orders per Customer, Profit Margin |
| 3.7 | **Regional revenue** (Bar) | 632, 192, 300, 250 | Axis `customers[region]`; Values Total Revenue; secondary label Profit Margin |
| 3.8 | **Revenue by state** (Filled map) | 940, 192, 324, 250 | Location `customers[state]` (data category State/Province); Colour saturation Total Revenue; tooltip Profit Margin. If your map visual is blocked by tenant policy, use a bar chart by state instead |
| 3.9 | **Purchasing behaviour** (Column) | 16, 450, 300, 258 | Axis `customers[order_frequency_band]`; Values Customer Count (use `COUNT(customers[customer_id])` as an implicit count if you want to include never-bought customers) |
| 3.10 | **Repeat vs one-time customers** (100% stacked column) | 324, 450, 300, 258 | Axis `customers[segment]`; Values Repeat Customer Count and One-time Customers |
| 3.11 | **High-value customers** (Table) | 632, 450, 632, 258 | Columns `customers[customer_name]`, `customers[segment]`, `customers[region]`, Total Orders, Total Revenue, Total Profit; **Top N filter**: Top 10 by Total Revenue; data bars on Total Revenue. Add a card or text note: High-Value Customer Count (top 20%) |

## 6. Build order (suggested timeline)

1. **Data and model** (30 min): import, types, `dim_date`, relationships, calculated columns.
2. **Measures** (30 min): paste from `DAX_Measures.md`, verify the expected-value table with no slicers.
3. **Theme and page shell** (15 min): canvas size, theme, header band, slicers, sync slicers.
4. **Page 1** (30 min), **Page 2** (30 min), **Page 3** (30 min).
5. **Polish** (20 min): alignment, tooltips, bookmarks, alt text on every visual, tab order.

## 7. Quality checklist and screenshots

- [ ] Every KPI card matches the expected values in `DAX_Measures.md` (section 7) with no slicers applied.
- [ ] Selecting `Region = West` changes all three pages consistently; clearing slicers restores the totals.
- [ ] Category slicer = Furniture: Total Orders is smaller than the total (confirms the `order_items`-based order count works).
- [ ] No visual shows cancelled or returned revenue (they are excluded by the measures).
- [ ] Negative profit appears in coral everywhere (2.2, 2.5, 2.6, 1.13).
- [ ] Text is readable at 100% zoom; nothing overlaps; consistent fonts and spacing.

Save screenshots (Export -> PNG, or Windows Snipping Tool at 100%) as:
`images/dashboard_screenshots/01_executive_overview.png`, `02_product_analysis.png`, `03_customer_region_analysis.png`
and add them to the Screenshots section of `README.md`.

## 8. Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Total Orders much larger than expected | The measure counts `orders[order_id]` instead of `order_items[order_id]`, or the status filter is missing |
| Revenue differs from expected | Imported raw files instead of `data/processed/*_clean.csv`, or `revenue` column typed as text |
| Month-over-Month Growth is blank | `dim_date` not created from `orders[order_date]`, or `month_start` column missing |
| Prior-year revenue blank | `dim_date` not marked as a date table, or relationship #4 missing |
| Category slicer does not change order counts | Relationship `products -> order_items` missing or inactive |
| Map is empty | `customers[state]` data category not set to State or Province |
