# DAX Measures

> Data is **synthetic**. All measures use the table and column names from `Data_Model.md` and the business definitions used in the Python and SQL work:
> a **valid sale** is an order with `order_status = "Completed"`; **revenue** and **profit** come from the cleaned `order_items` columns.
> The measures were written to mirror the SQL queries (`sql/business_analysis.sql`) and the pandas calculations. They could **not** be executed in this build environment (no Power BI Desktop), so use the **expected values** below to verify them once you build the model.

Create the measures in the `_Measures` table (Home -> Enter data -> create an empty table named `_Measures`, then add measures to it).
Display-folder suggestions are in brackets.

## 1. Core KPI measures [KPIs]

### Total Revenue
```dax
Total Revenue =
CALCULATE (
    SUM ( order_items[revenue] ),
    orders[order_status] = "Completed"
)
```
Sum of line revenue for completed orders only. Returned and cancelled orders are excluded so revenue is not overstated. Format: `#,0`. **Expected (no filters): 417,397,871.14**

### Total Profit
```dax
Total Profit =
CALCULATE (
    SUM ( order_items[profit] ),
    orders[order_status] = "Completed"
)
```
Revenue minus cost of goods sold (`quantity x unit_cost`), completed orders only. **Expected: 74,482,783.85**

### Total Orders
```dax
Total Orders =
CALCULATE (
    DISTINCTCOUNT ( order_items[order_id] ),
    orders[order_status] = "Completed"
)
```
Counts distinct completed orders **through `order_items`** so Category / Sub-category slicers (which filter order lines, not the orders table) are respected. **Expected: 19,520**

### Average Order Value
```dax
Average Order Value =
DIVIDE ( [Total Revenue], [Total Orders] )
```
Revenue per completed order. `DIVIDE` avoids divide-by-zero errors. **Expected: 21,383.09**

### Profit Margin
```dax
Profit Margin =
DIVIDE ( [Total Profit], [Total Revenue] )
```
Profit as a share of revenue. Format as percentage (1 decimal). **Expected: 17.84 %**

### Quantity Sold
```dax
Quantity Sold =
CALCULATE (
    SUM ( order_items[quantity] ),
    orders[order_status] = "Completed"
)
```
Units sold on completed orders. **Expected: 193,739**

## 2. Returns and cancellations [Quality]

```dax
Returned Orders =
CALCULATE (
    DISTINCTCOUNT ( order_items[order_id] ),
    orders[order_status] = "Returned"
)
```
**Expected: 1,361**

```dax
Return Rate =
DIVIDE ( [Returned Orders], [Returned Orders] + [Total Orders] )
```
Returned orders as a share of orders that were delivered (Completed + Returned). Same definition as SQL Q18/Q19. **Expected: 6.52 %**

```dax
Cancelled Orders =
CALCULATE (
    DISTINCTCOUNT ( order_items[order_id] ),
    orders[order_status] = "Cancelled"
)
```
**Expected: 859**

```dax
Cancellation Rate =
DIVIDE ( [Cancelled Orders], [Cancelled Orders] + [Returned Orders] + [Total Orders] )
```
Cancelled orders as a share of **all** orders. **Expected: 3.95 %**

> Do not add an `order_status` slicer to report pages: these measures set the status themselves, so a slicer would be ignored and confuse users.

## 3. Time intelligence [Time]

### Monthly Revenue
```dax
Monthly Revenue =
VAR _m = MAX ( dim_date[month_start] )
RETURN
    CALCULATE (
        [Total Revenue],
        REMOVEFILTERS ( dim_date ),
        dim_date[month_start] = _m
    )
```
Revenue of the month in context. In a chart with a month axis this is that month's revenue; in a card it returns the **latest month inside the current date selection**. (With no date filter that is December 2024: expected **19,126,112.73**.)

### Previous Month Revenue
```dax
Previous Month Revenue =
VAR _m = MAX ( dim_date[month_start] )
RETURN
    CALCULATE (
        [Total Revenue],
        REMOVEFILTERS ( dim_date ),
        dim_date[month_start] = EDATE ( _m, -1 )
    )
```
Revenue of the month before the one in context. Works in charts and cards (a plain `DATEADD` would shift a whole multi-month range instead). Expected for Dec 2024 context: **17,861,857.46** (November 2024).

### Month-over-Month Growth
```dax
Month-over-Month Growth =
DIVIDE ( [Monthly Revenue] - [Previous Month Revenue], [Previous Month Revenue] )
```
Percentage change versus the previous month. Format `0.0%;-0.0%`. Expected for Dec 2024: **7.08 %**. Used for the KPI card "Monthly Sales Growth".

### Revenue Previous Year
```dax
Revenue Previous Year =
CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( dim_date[Date] ) )
```
Revenue in the same period one year earlier (for the "sales comparison" chart).

### Revenue YoY Growth
```dax
Revenue YoY Growth =
DIVIDE ( [Total Revenue] - [Revenue Previous Year], [Revenue Previous Year] )
```
Year-over-year change. With the date slicer on calendar year 2024: expected **20.39 %** (2024 revenue 166,609,159.44 vs 2023 revenue 138,386,597.65).

## 4. Customer measures [Customers]

### Customer Count
```dax
Customer Count =
COUNTROWS (
    FILTER ( VALUES ( customers[customer_id] ), [Total Orders] > 0 )
)
```
Customers with at least one completed order in the current filter context. Customers that never bought are not counted. **Expected: 1,639**

### Repeat Customer Count
```dax
Repeat Customer Count =
COUNTROWS (
    FILTER ( VALUES ( customers[customer_id] ), [Total Orders] >= 2 )
)
```
Customers with two or more completed orders in the current context. **Expected: 1,397**

### Repeat Customer Rate
```dax
Repeat Customer Rate =
DIVIDE ( [Repeat Customer Count], [Customer Count] )
```
**Expected: 85.23 %**. Note: very high because the synthetic generator creates many orders per customer; it is not a real-world benchmark.

### One-time Customers
```dax
One-time Customers =
[Customer Count] - [Repeat Customer Count]
```

### Orders per Customer
```dax
Orders per Customer =
DIVIDE ( [Total Orders], [Customer Count] )
```
**Expected: 11.91**

### Revenue per Customer
```dax
Revenue per Customer =
DIVIDE ( [Total Revenue], [Customer Count] )
```
**Expected: 254,666.18**

### High-Value Threshold (top 20%)
```dax
High-Value Threshold =
PERCENTILEX.INC (
    ALLSELECTED ( customers[customer_id] ),
    IF ( [Total Revenue] > 0, [Total Revenue] ),
    0.8
)
```
The revenue level that separates the top 20% of buying customers (inside the current slicer selection) from the rest. `IF` removes customers with no sales so they do not drag the percentile down. Expected (no filters): **402,154.87**

### High-Value Customer Count
```dax
High-Value Customer Count =
VAR _t = [High-Value Threshold]
RETURN
    COUNTROWS (
        FILTER ( VALUES ( customers[customer_id] ), [Total Revenue] >= _t )
    )
```
Expected (no filters): **328** customers (about 20% of buyers).

## 5. Product, discount and share measures [Analysis]

```dax
Average Discount =
CALCULATE ( AVERAGE ( order_items[discount] ), orders[order_status] = "Completed" )
```
Average discount per order line. Format `0.0%`. **Expected: 8.28 %**

```dax
Revenue Share =
DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALLSELECTED () ) )
```
Share of revenue within the current slicer selection (for % of total labels).

```dax
Profit per Unit =
DIVIDE ( [Total Profit], [Quantity Sold] )
```

```dax
Loss-making Revenue =
CALCULATE (
    [Total Revenue],
    FILTER ( VALUES ( products[product_id] ), [Total Profit] < 0 )
)
```
Revenue from products whose total profit (in the current context) is negative. Use it to size the problem on the Product page.

## 6. Number formats

| Measure | Format |
|---|---|
| Total Revenue, Total Profit, Monthly Revenue, Previous Month Revenue, Revenue Previous Year | `#,0` (or display units: Millions, 1 decimal) |
| Average Order Value, Revenue per Customer, Profit per Unit | `#,0` |
| Profit Margin, Return Rate, Cancellation Rate, Repeat Customer Rate, Average Discount, Revenue Share | `0.0%` |
| Month-over-Month Growth, Revenue YoY Growth | `+0.0%;-0.0%;0.0%` |
| Total Orders, Quantity Sold, Customer Count, Repeat Customer Count | `#,0` |

## 7. Expected-value check (no slicers applied)

| Measure | Expected value |
|---|---:|
| Total Revenue | 417,397,871.14 |
| Total Profit | 74,482,783.85 |
| Total Orders | 19,520 |
| Average Order Value | 21,383.09 |
| Profit Margin | 17.84 % |
| Quantity Sold | 193,739 |
| Return Rate | 6.52 % |
| Cancellation Rate | 3.95 % |
| Customer Count | 1,639 |
| Repeat Customer Count | 1,397 |
| Monthly Revenue (latest month, Dec 2024) | 19,126,112.73 |
| Previous Month Revenue (Nov 2024) | 17,861,857.46 |
| Month-over-Month Growth (Dec 2024) | 7.08 % |

These are the values produced by `python/generate_reports.py` and reproduced exactly by SQL Q02 and Q18-Q21 (see `reports/Validation_Summary.md`). Small display differences (rounding) are expected; anything larger means a relationship, data type or measure is set up differently.
