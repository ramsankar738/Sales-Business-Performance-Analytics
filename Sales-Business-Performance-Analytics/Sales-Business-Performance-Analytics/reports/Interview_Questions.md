# Interview Preparation: Questions and Answers

> Answers use numbers computed from the synthetic dataset. Adapt the wording to your own voice, and be honest about what you built yourself.

## Project and context

**Q: Walk me through this project in two minutes.**

I built an end-to-end analytics project on a synthetic four-table retail dataset. I cleaned it in Pandas (25 documented decisions), explored it in a notebook, reproduced the KPIs in 29 SQL queries, and designed a three-page Power BI dashboard with 27 DAX measures. The headline finding: revenue grew 20.4% in 2024 but margin slipped from 18.2% to 17.6%, mainly because discounts above 20% generated a INR 5.25M loss. I quantified a discount-cap scenario worth INR 7.3M to INR 9.3M of profit.

**Q: Why did you use synthetic data? Is that a weakness?**

I had no access to a shareable real dataset, so I generated one with realistic structure and deliberately injected quality problems so the cleaning work is genuine. I state clearly in the README that it is synthetic and that findings describe this data only. The workflow (cleaning, SQL, DAX, insight-to-recommendation) transfers directly to real data; I would swap the CSVs and re-run.

**Q: What business question were you answering?**

Is growth profitable, and where does profit come from or leak away? That drove the analysis of categories, products, regions, discounts, returns and customers.

## Data cleaning

**Q: What data quality issues did you find and how did you handle them?**

Duplicates (customers, products, orders, lines), missing values (discount, payment method, city, sub-category), inconsistent text (segment, status, category), two date formats, ship dates before order dates, orphan foreign keys, negative or zero quantities, discounts typed as whole percentages, and price and quantity outliers. Each decision and its row count is in `reports/Data_Cleaning_Log.md`.

**Q: How did you treat outliers?**

I did not trim blindly. The IQR upper fence for quantity was 12, which flagged over 1,500 genuine bulk lines, so deleting them would have removed real sales. I only removed quantities above 50, which are clearly typos for this product mix, and replaced prices more than 2x or less than 0.5x list price with the list price.

**Q: Why did you fill missing discounts with 0?**

It is an assumption: a blank discount most plausibly means none was applied. It affected about 700 lines (1.5%). I documented it and, in a real project, would confirm it with the data owner.

**Q: How did you validate relationships between tables?**

Unique primary keys and foreign-key membership checks in a `validate()` function that raises an error if any rule breaks, plus an orphan-key query inside the database (SQL Q01).

## EDA and insights

**Q: What were your top three insights?**

1) Discounts above 20% lose money: margin -13.0% on INR 40.3M revenue. 2) Bookcases and Tables are loss-making (-5.6% and -3.0% margin). 3) Seasonality: Nov and Dec run about 1.4x an average month while January falls to about 0.77x.

**Q: Do discounts increase sales volume?**

Slightly. A naive comparison is misleading because high discounts are concentrated in Furniture, which sells fewer units per line (a mix effect). Within the same sub-category, units per line rise about 27% between undiscounted and 30%+ discounted lines, far smaller than the 30%+ price cut, so profit falls.

**Q: What is a break-even discount?**

The discount equal to a product's margin at list price. For example Tables earn about 21% at list price, so any discount above that loses money on every unit. 1,587 lines were discounted beyond their sub-category break-even.

**Q: How did you define return rate?**

Returned orders divided by (Completed + Returned orders): 6.5%. Cancellations are a separate rate over all orders: 4.0%. I defined them explicitly because the denominator changes the story.

**Q: Which finding would you be cautious about?**

The repeat-customer rate (85.2%). The generator creates about 19,520 orders for only 2,000 customers, so it is unrealistically high. I flagged it in the report rather than presenting it as a benchmark.

## SQL

**Q: How do you calculate month-over-month growth in SQL?**

Aggregate revenue by month in a CTE, then use `LAG(revenue) OVER (ORDER BY month)` and compute `(revenue - lag) / lag`. See Q04; Q05 uses `PARTITION BY month` for same-month year-over-year.

**Q: Explain a window-function query from the project.**

Q27 ranks products inside each category by profit with `RANK() OVER (PARTITION BY category ORDER BY profit DESC)` in a CTE, then filters to the top three. Q24 uses `NTILE(4)` three times for an RFM segmentation.

**Q: How did you ensure SQL matches Python?**

I loaded the same cleaned CSVs into the database, ran every query, and reconciled 39 figures (KPIs, yearly, category, region, segment, discount bands, repeat customers, returns) against pandas: 39 matched.

**Q: Why count distinct orders through order_items?**

Because a product filter only reaches order lines, not the orders table. Counting `order_items.order_id` keeps order counts correct when a category is selected; counting `orders.order_id` would ignore the category filter.

## Power BI and DAX

**Q: Describe your data model.**

A star-style model: `order_items` as the fact table, `orders` as a header table (status, date), and `customers`, `products`, `dim_date` as dimensions, with four one-to-many, single-direction relationships. No bi-directional filters, so measure behaviour stays predictable.

**Q: Explain Total Revenue and why you used CALCULATE.**

`CALCULATE(SUM(order_items[revenue]), orders[order_status] = "Completed")`. CALCULATE changes the filter context so only completed orders count, which keeps returns and cancellations out of the KPI regardless of slicers.

**Q: How does your month-over-month measure work?**

It captures the month in context with `MAX(dim_date[month_start])`, removes date filters, and evaluates revenue for that month and for `EDATE(month, -1)`. That works on a monthly chart and on a card showing the latest month in the slicer selection.

**Q: How would you find high-value customers in DAX?**

`PERCENTILEX.INC` over the selected customers using total revenue to get the 80th percentile threshold, then count customers at or above it.

**Q: Was the dashboard built and tested?**

I designed the model, measures and page layouts, with expected values for each KPI. I should be upfront: replace this answer with your own experience once you have built it in Power BI Desktop and matched the KPIs.

## Business thinking

**Q: What would you recommend to management first?**

Introduce a 20% discount ceiling with sub-category break-even rules. The scenario, holding prices and costs constant, raises profit by INR 9.3M if units are retained and still by INR 7.3M if half the units on affected lines are lost, because those lines currently lose money.

**Q: What are the risks to the business in this data?**

Margin erosion, discount leakage, loss-making furniture lines, 63% revenue dependence on Technology, Oct-Dec seasonality (33% of 2024 revenue) and customer concentration (top 20% = 64% of revenue).

**Q: What would you do with more time or real data?**

Test discount effects with price-elasticity models or A/B tests, build cohort retention and customer lifetime value, forecast demand with seasonality, and add automated data-quality tests and a scheduled Power BI refresh.
