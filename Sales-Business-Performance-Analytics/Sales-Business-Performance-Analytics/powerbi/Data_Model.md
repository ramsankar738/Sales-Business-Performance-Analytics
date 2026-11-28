# Power BI Data Model

> Data is **synthetic**. Import the **cleaned** files in `data/processed/` (not the raw CSVs) so keys and values are already validated.
> Built to be reproducible in Power BI Desktop; no `.pbix` file is shipped in this repository.

## 1. Tables to import

| Power BI table | Source file | Grain | Rows |
|---|---|---|---:|
| `customers` | `data/processed/customers_clean.csv` | one row per customer | 2,000 |
| `products` | `data/processed/products_clean.csv` | one row per product | 102 |
| `orders` | `data/processed/orders_clean.csv` | one row per order | 21,740 |
| `order_items` | `data/processed/order_items_clean.csv` | one row per order line | 46,514 |
| `dim_date` | calculated table (DAX below) | one row per calendar day | 1,096 |
| `_Measures` | empty table that only stores measures | n/a | n/a |

Do **not** import `sales_master.csv`; the star schema below replaces it and keeps the model small and fast.

## 2. Power Query steps (Home -> Get Data -> Text/CSV)

1. Import each of the four files above and click **Transform Data**.
2. Set data types exactly as follows (keep **Using Locale** English (United States) for the dates):

| Table | Column | Type |
|---|---|---|
| customers | `signup_date` | Date |
| products | `unit_cost`, `list_price` | Fixed decimal number |
| orders | `order_date`, `ship_date` | Date |
| orders | `ship_days` | Whole number |
| order_items | `quantity` | Whole number |
| order_items | `unit_price`, `revenue`, `cost`, `profit` | Fixed decimal number |
| order_items | `discount` | Decimal number |
| all tables | ID columns, text columns | Text |

3. Rename the queries to the lower-case table names in section 1 (the DAX in `DAX_Measures.md` uses those names).
4. **Close & Apply**.

## 3. Relationship diagram

```
                customers                         products                dim_date
              (customer_id PK)                  (product_id PK)           (Date PK)
                     | 1                               | 1                    | 1
                     |                                 |                      |
                     | *                               |                      | *
                  orders  <------------ 1:* ---------> order_items            |
              (order_id PK)                (order_id)  (order_item_id PK)     |
              (customer_id FK)                         (order_id FK)          |
              (order_date FK) ---------------------------------------------- *
                                                       (product_id FK) * ---- 1 products
```

| # | From (one side) | To (many side) | Cardinality | Cross-filter direction | Active |
|---|---|---|---|---|---|
| 1 | `customers[customer_id]` | `orders[customer_id]` | One-to-many | Single (customers -> orders) | Yes |
| 2 | `orders[order_id]` | `order_items[order_id]` | One-to-many | Single (orders -> order_items) | Yes |
| 3 | `products[product_id]` | `order_items[product_id]` | One-to-many | Single (products -> order_items) | Yes |
| 4 | `dim_date[Date]` | `orders[order_date]` | One-to-many | Single (dim_date -> orders) | Yes |

**Why this design**
- A classic **star/snowflake** layout: `order_items` is the fact table; `orders` is a header table that carries the status and date; `customers`, `products` and `dim_date` are dimensions.
- All filters flow **downhill** (single direction), so a Region slicer on `customers` filters `orders` and then `order_items`, and a Category slicer on `products` filters `order_items`. No bi-directional relationships are needed, which avoids ambiguity and keeps measures predictable.
- Because `products` filters `order_items` but **not** `orders`, order counts are computed with `DISTINCTCOUNT(order_items[order_id])` (not `orders[order_id]`). That way Category and Sub-category slicers affect order counts correctly.
- Status logic lives in the measures (`orders[order_status] = "Completed"`), so one dashboard shows revenue, returns and cancellations without separate tables.

## 4. Calculated table: `dim_date`

Modeling -> New table:

```dax
dim_date =
VAR _start = DATE ( YEAR ( MIN ( orders[order_date] ) ), 1, 1 )
VAR _end   = DATE ( YEAR ( MAX ( orders[order_date] ) ), 12, 31 )
RETURN
    ADDCOLUMNS (
        CALENDAR ( _start, _end ),
        "year",         YEAR ( [Date] ),
        "quarter",      "Q" & QUARTER ( [Date] ),
        "month_number", MONTH ( [Date] ),
        "month_name",   FORMAT ( [Date], "MMM" ),
        "month_start",  DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
        "year_month",   FORMAT ( [Date], "YYYY-MM" )
    )
```

After creating it:
1. Table tools -> **Mark as date table** -> choose `Date`.
2. Select `month_name` -> Column tools -> **Sort by column** -> `month_number`.
3. Select `year_month` -> **Sort by column** -> `month_start`.
4. Create relationship #4 in Model view (drag `dim_date[Date]` to `orders[order_date]`).

## 5. Calculated columns

```dax
-- order_items: discount band (labels match SQL Q16 and the Python analysis)
discount_band =
SWITCH (
    TRUE (),
    order_items[discount] = 0,    "1) No discount",
    order_items[discount] <= 0.1, "2) 1-10%",
    order_items[discount] <= 0.2, "3) 11-20%",
    order_items[discount] <= 0.3, "4) 21-30%",
    order_items[discount] <= 0.4, "5) 31-40%",
    "6) Over 40%"
)
```

```dax
-- customers: completed orders per customer (used to bucket purchasing behaviour)
completed_orders =
CALCULATE (
    DISTINCTCOUNT ( order_items[order_id] ),
    orders[order_status] = "Completed"
)
```

```dax
-- customers: order frequency band
order_frequency_band =
SWITCH (
    TRUE (),
    customers[completed_orders] = 0,  "0 (never bought)",
    customers[completed_orders] <= 2, "1-2",
    customers[completed_orders] <= 5, "3-5",
    customers[completed_orders] <= 10, "6-10",
    "11+"
)
```
Sort `order_frequency_band` with a small helper column if you want the buckets in numeric order (or sort the visual by the band label, which already sorts correctly except "0 (never bought)", which also sorts first).

Reference distribution (all 2,000 customers): 0 (never bought): 361, 1-2: 395, 3-5: 331, 6-10: 297, 11+: 616.

## 6. Hierarchies and data categories

| Item | Setup |
|---|---|
| Product hierarchy | `products[category]` -> `products[sub_category]` -> `products[product_name]` |
| Geography hierarchy | `customers[region]` -> `customers[state]` -> `customers[city]` |
| Data category | `customers[state]` = State or Province; `customers[city]` = City (needed for the map visual) |
| Hide from report view | all ID columns, `ship_days`, `cost`, `unit_cost` (keep the model clean for report authors) |
| Number formats | `revenue`, `profit`, `cost`: `#,0`; `discount`: `0%`; measures: see `DAX_Measures.md` |

## 7. Model checks

- Model view shows **4 relationships**, all one-to-many, all single direction, no inactive lines.
- `Total Orders` with no filters equals **19,520** and `Total Revenue` equals **417,397,871.14**. If not, see the troubleshooting list in `Dashboard_Guide.md`.
