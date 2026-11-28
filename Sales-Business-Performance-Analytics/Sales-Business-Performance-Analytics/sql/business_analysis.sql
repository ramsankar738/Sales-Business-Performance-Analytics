-- =====================================================================
-- business_analysis.sql  |  Sales & Business Performance Analytics (SYNTHETIC data)
-- Target: MySQL 8.0+   |   Run after sql/schema.sql
-- Each query is preceded by the business question it answers.
--
-- BUSINESS DEFINITIONS (identical in Python and DAX)
--   revenue  = quantity * unit_price * (1 - discount)   (stored in order_items.revenue)
--   profit   = revenue - quantity * unit_cost            (stored in order_items.profit)
--   Valid sale = orders.order_status = 'Completed'. Returned and Cancelled orders are
--   excluded from revenue/profit KPIs and analysed separately.
--   Return rate       = Returned orders / (Completed + Returned orders)
--   Cancellation rate = Cancelled orders / all orders
-- =====================================================================
USE sales_analytics;

-- [Q01] Data integrity check: are there orphan keys? (all counts should be 0)
SELECT
    (SELECT COUNT(*) FROM orders o      LEFT JOIN customers c ON c.customer_id = o.customer_id WHERE c.customer_id IS NULL) AS orphan_orders,
    (SELECT COUNT(*) FROM order_items i LEFT JOIN orders o    ON o.order_id    = i.order_id    WHERE o.order_id    IS NULL) AS orphan_items_order,
    (SELECT COUNT(*) FROM order_items i LEFT JOIN products p  ON p.product_id  = i.product_id  WHERE p.product_id  IS NULL) AS orphan_items_product,
    (SELECT COUNT(*) FROM order_items WHERE ROUND(quantity * unit_price * (1 - discount) - revenue, 1) <> 0) AS revenue_formula_mismatch;

-- [Q02] Headline KPIs: how is the business performing overall?
SELECT
    ROUND(SUM(i.revenue), 2)                                   AS total_revenue,
    ROUND(SUM(i.profit), 2)                                    AS total_profit,
    COUNT(DISTINCT o.order_id)                                 AS total_orders,
    ROUND(SUM(i.revenue) / COUNT(DISTINCT o.order_id), 2)      AS avg_order_value,
    ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2)             AS profit_margin_pct,
    SUM(i.quantity)                                            AS total_quantity_sold,
    COUNT(DISTINCT o.customer_id)                              AS active_customers
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'Completed';

-- [Q03] Yearly revenue, profit and year-over-year growth (LAG window function)
WITH yearly AS (
    SELECT YEAR(o.order_date) AS order_year,
           SUM(i.revenue)     AS revenue,
           SUM(i.profit)      AS profit
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY YEAR(o.order_date)
)
SELECT order_year,
       ROUND(revenue, 2) AS revenue,
       ROUND(profit, 2)  AS profit,
       ROUND(100 * profit / revenue, 2) AS profit_margin_pct,
       ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY order_year))
                 / LAG(revenue) OVER (ORDER BY order_year), 2) AS revenue_yoy_pct,
       ROUND(100 * (profit - LAG(profit) OVER (ORDER BY order_year))
                 / LAG(profit) OVER (ORDER BY order_year), 2)  AS profit_yoy_pct
FROM yearly
ORDER BY order_year;

-- [Q04] Monthly revenue trend with month-over-month growth (CTE + LAG)
WITH monthly AS (
    SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS year_month_key,
           SUM(i.revenue) AS revenue,
           SUM(i.profit)  AS profit
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
)
SELECT year_month_key,
       ROUND(revenue, 2) AS revenue,
       ROUND(profit, 2)  AS profit,
       ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY year_month_key))
                 / LAG(revenue) OVER (ORDER BY year_month_key), 2) AS revenue_mom_pct
FROM monthly
ORDER BY year_month_key;

-- [Q05] Same-month year-over-year comparison: is each month growing vs. the same month last year?
WITH monthly AS (
    SELECT YEAR(o.order_date) AS order_year, MONTH(o.order_date) AS order_month, SUM(i.revenue) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY YEAR(o.order_date), MONTH(o.order_date)
)
SELECT order_year, order_month,
       ROUND(revenue, 2) AS revenue,
       ROUND(LAG(revenue) OVER (PARTITION BY order_month ORDER BY order_year), 2) AS same_month_prev_year,
       ROUND(100 * (revenue - LAG(revenue) OVER (PARTITION BY order_month ORDER BY order_year))
                 / LAG(revenue) OVER (PARTITION BY order_month ORDER BY order_year), 2) AS yoy_pct
FROM monthly
ORDER BY order_year, order_month;

-- [Q06] Top 10 products by revenue: which products drive the top line?
SELECT p.product_id, p.product_name, p.category, p.sub_category,
       SUM(i.quantity)           AS units_sold,
       ROUND(SUM(i.revenue), 2)  AS revenue,
       ROUND(SUM(i.profit), 2)   AS profit
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category, p.sub_category
ORDER BY revenue DESC
LIMIT 10;

-- [Q07] Top 10 most profitable products: which products actually create profit?
SELECT p.product_id, p.product_name, p.category, p.sub_category,
       ROUND(SUM(i.revenue), 2) AS revenue,
       ROUND(SUM(i.profit), 2)  AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2) AS profit_margin_pct
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category, p.sub_category
ORDER BY profit DESC
LIMIT 10;

-- [Q08] 10 least profitable products: where are we losing money?
SELECT p.product_id, p.product_name, p.category, p.sub_category,
       ROUND(SUM(i.revenue), 2) AS revenue,
       ROUND(SUM(i.profit), 2)  AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2) AS profit_margin_pct,
       ROUND(100 * AVG(i.discount), 1) AS avg_discount_pct
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category, p.sub_category
ORDER BY profit ASC
LIMIT 10;

-- [Q09] Category performance with revenue share (window SUM over the whole result)
SELECT p.category,
       ROUND(SUM(i.revenue), 2) AS revenue,
       ROUND(SUM(i.profit), 2)  AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2) AS profit_margin_pct,
       ROUND(100 * SUM(i.revenue) / SUM(SUM(i.revenue)) OVER (), 2) AS revenue_share_pct,
       ROUND(100 * SUM(i.profit)  / SUM(SUM(i.profit))  OVER (), 2) AS profit_share_pct
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;

-- [Q10] Sub-category performance: which product lines make or lose money?
SELECT p.category, p.sub_category,
       ROUND(SUM(i.revenue), 2) AS revenue,
       ROUND(SUM(i.profit), 2)  AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2) AS profit_margin_pct,
       ROUND(100 * AVG(i.discount), 1) AS avg_discount_pct
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.category, p.sub_category
ORDER BY profit_margin_pct ASC;

-- [Q11] Best sub-category inside each category by profit (ROW_NUMBER + PARTITION BY)
WITH sub AS (
    SELECT p.category, p.sub_category, SUM(i.profit) AS profit
    FROM order_items i
    JOIN orders o   ON o.order_id = i.order_id
    JOIN products p ON p.product_id = i.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.category, p.sub_category
),
ranked AS (
    SELECT category, sub_category, ROUND(profit, 2) AS profit,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY profit DESC) AS rn
    FROM sub
)
SELECT category, sub_category, profit
FROM ranked
WHERE rn = 1
ORDER BY profit DESC;

-- [Q12] Regional performance: revenue, profit, margin and customers per region
SELECT c.region,
       COUNT(DISTINCT c.customer_id)                         AS active_customers,
       COUNT(DISTINCT o.order_id)                            AS orders,
       ROUND(SUM(i.revenue), 2)                              AS revenue,
       ROUND(SUM(i.profit), 2)                               AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2)        AS profit_margin_pct,
       ROUND(SUM(i.revenue) / COUNT(DISTINCT c.customer_id), 2) AS revenue_per_customer,
       ROUND(100 * AVG(i.discount), 2)                       AS avg_discount_pct
FROM order_items i
JOIN orders o    ON o.order_id = i.order_id
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'Completed'
GROUP BY c.region
ORDER BY revenue DESC;

-- [Q13] Region x category profit margin: where does each category earn the most or least?
SELECT c.region,
       ROUND(100 * SUM(CASE WHEN p.category = 'Technology'      THEN i.profit END) / SUM(CASE WHEN p.category = 'Technology'      THEN i.revenue END), 2) AS technology_margin_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Furniture'       THEN i.profit END) / SUM(CASE WHEN p.category = 'Furniture'       THEN i.revenue END), 2) AS furniture_margin_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Office Supplies' THEN i.profit END) / SUM(CASE WHEN p.category = 'Office Supplies' THEN i.revenue END), 2) AS office_supplies_margin_pct
FROM order_items i
JOIN orders o    ON o.order_id = i.order_id
JOIN customers c ON c.customer_id = o.customer_id
JOIN products p  ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY c.region
ORDER BY c.region;

-- [Q14] Customer segmentation: size, spend, order value and purchase frequency per segment
SELECT c.segment,
       COUNT(DISTINCT c.customer_id)                                  AS active_customers,
       COUNT(DISTINCT o.order_id)                                     AS orders,
       ROUND(SUM(i.revenue), 2)                                       AS revenue,
       ROUND(SUM(i.profit), 2)                                        AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2)                 AS profit_margin_pct,
       ROUND(SUM(i.revenue) / COUNT(DISTINCT o.order_id), 2)          AS avg_order_value,
       ROUND(COUNT(DISTINCT o.order_id) / COUNT(DISTINCT c.customer_id), 2) AS orders_per_customer
FROM order_items i
JOIN orders o    ON o.order_id = i.order_id
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'Completed'
GROUP BY c.segment
ORDER BY revenue DESC;

-- [Q15] Average order value by year: is the typical basket getting bigger?
SELECT YEAR(o.order_date) AS order_year,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(i.revenue) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value,
       ROUND(SUM(i.quantity) / COUNT(DISTINCT o.order_id), 2) AS units_per_order
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'Completed'
GROUP BY YEAR(o.order_date)
ORDER BY order_year;

-- [Q16] Discount analysis: how does profit change as the discount deepens?
SELECT CASE WHEN i.discount = 0    THEN '1) No discount'
            WHEN i.discount <= 0.10 THEN '2) Up to 10%'
            WHEN i.discount <= 0.20 THEN '3) 11-20%'
            WHEN i.discount <= 0.30 THEN '4) 21-30%'
            WHEN i.discount <= 0.40 THEN '5) 31-40%'
            ELSE                         '6) Over 40%' END AS discount_band,
       COUNT(*)                                       AS order_lines,
       SUM(i.quantity)                                AS units,
       ROUND(SUM(i.revenue), 2)                       AS revenue,
       ROUND(SUM(i.profit), 2)                        AS profit,
       ROUND(100 * SUM(i.profit) / SUM(i.revenue), 2) AS profit_margin_pct,
       ROUND(AVG(i.quantity), 2)                      AS avg_units_per_line
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'Completed'
GROUP BY discount_band
ORDER BY discount_band;

-- [Q17] Which sub-categories lose money because of heavy discounting? (lines with discount >= 30%)
SELECT p.category, p.sub_category,
       COUNT(*)                         AS lines_with_30pct_plus_discount,
       ROUND(SUM(i.revenue), 2)         AS revenue,
       ROUND(SUM(i.profit), 2)          AS profit
FROM order_items i
JOIN orders o   ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed' AND i.discount >= 0.30
GROUP BY p.category, p.sub_category
ORDER BY profit ASC;

-- [Q18] Returns and cancellations: order status mix and revenue at risk
SELECT o.order_status,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(100 * COUNT(DISTINCT o.order_id) / SUM(COUNT(DISTINCT o.order_id)) OVER (), 2) AS pct_of_orders,
       ROUND(SUM(i.revenue), 2)   AS revenue_value
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
GROUP BY o.order_status
ORDER BY orders DESC;

-- [Q19] Return rate by category (orders containing the category; Returned / (Completed + Returned))
SELECT p.category,
       COUNT(DISTINCT CASE WHEN o.order_status = 'Returned'  THEN o.order_id END) AS returned_orders,
       COUNT(DISTINCT CASE WHEN o.order_status = 'Completed' THEN o.order_id END) AS completed_orders,
       ROUND(100 * COUNT(DISTINCT CASE WHEN o.order_status = 'Returned' THEN o.order_id END)
             / COUNT(DISTINCT CASE WHEN o.order_status IN ('Completed', 'Returned') THEN o.order_id END), 2) AS return_rate_pct
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
JOIN products p    ON p.product_id = i.product_id
GROUP BY p.category
ORDER BY return_rate_pct DESC;

-- [Q20] Payment method analysis: order count, revenue and average order value by payment method
SELECT o.payment_method,
       COUNT(DISTINCT o.order_id)                                  AS orders,
       ROUND(SUM(i.revenue), 2)                                    AS revenue,
       ROUND(SUM(i.revenue) / COUNT(DISTINCT o.order_id), 2)       AS avg_order_value,
       ROUND(100 * COUNT(DISTINCT o.order_id) / SUM(COUNT(DISTINCT o.order_id)) OVER (), 2) AS pct_of_orders
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'Completed'
GROUP BY o.payment_method
ORDER BY orders DESC;

-- [Q21] Repeat customers: what share of buyers come back, and how much revenue do they bring?
WITH cust AS (
    SELECT o.customer_id,
           COUNT(DISTINCT o.order_id) AS orders,
           SUM(i.revenue)             AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
)
SELECT COUNT(*)                                             AS buying_customers,
       SUM(CASE WHEN orders >= 2 THEN 1 ELSE 0 END)         AS repeat_customers,
       ROUND(100 * SUM(CASE WHEN orders >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_customer_pct,
       ROUND(100 * SUM(CASE WHEN orders >= 2 THEN revenue ELSE 0 END) / SUM(revenue), 2) AS repeat_revenue_share_pct,
       ROUND(AVG(orders), 2)                                AS avg_orders_per_customer
FROM cust;

-- [Q22] Top 10 customers by revenue with RANK (high-value customers)
WITH cust AS (
    SELECT c.customer_id, c.customer_name, c.segment, c.region,
           COUNT(DISTINCT o.order_id) AS orders,
           SUM(i.revenue)             AS revenue,
           SUM(i.profit)              AS profit
    FROM order_items i
    JOIN orders o    ON o.order_id = i.order_id
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'Completed'
    GROUP BY c.customer_id, c.customer_name, c.segment, c.region
)
SELECT RANK() OVER (ORDER BY revenue DESC) AS revenue_rank,
       customer_id, customer_name, segment, region, orders,
       ROUND(revenue, 2) AS revenue, ROUND(profit, 2) AS profit
FROM cust
ORDER BY revenue_rank
LIMIT 10;

-- [Q23] Customer value tiers: how concentrated is revenue? (NTILE quartiles)
WITH cust AS (
    SELECT o.customer_id, SUM(i.revenue) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
),
tiers AS (
    SELECT customer_id, revenue, NTILE(4) OVER (ORDER BY revenue DESC) AS value_quartile
    FROM cust
)
SELECT value_quartile,
       COUNT(*)                         AS customers,
       ROUND(SUM(revenue), 2)           AS revenue,
       ROUND(100 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct,
       ROUND(AVG(revenue), 2)           AS avg_revenue_per_customer
FROM tiers
GROUP BY value_quartile
ORDER BY value_quartile;

-- [Q24] RFM-style segmentation (Recency, Frequency, Monetary) using CTEs and NTILE
WITH cust AS (
    SELECT o.customer_id,
           MAX(o.order_date)          AS last_order_date,
           COUNT(DISTINCT o.order_id) AS frequency,
           SUM(i.revenue)             AS monetary
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
),
scored AS (
    SELECT customer_id,
           DATEDIFF((SELECT MAX(order_date) FROM orders), last_order_date) AS recency_days,
           frequency, monetary,
           NTILE(4) OVER (ORDER BY last_order_date ASC) AS r_score,   -- 4 = most recent
           NTILE(4) OVER (ORDER BY frequency ASC)       AS f_score,   -- 4 = most frequent
           NTILE(4) OVER (ORDER BY monetary ASC)        AS m_score    -- 4 = highest spend
    FROM cust
),
labelled AS (
    SELECT *,
           CASE WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
                WHEN r_score <= 2 AND f_score >= 3                  THEN 'At risk (loyal but inactive)'
                WHEN r_score >= 3 AND f_score <= 2                  THEN 'Recent / developing'
                ELSE 'Low engagement' END AS rfm_segment
    FROM scored
)
SELECT rfm_segment,
       COUNT(*)                   AS customers,
       ROUND(AVG(recency_days), 0) AS avg_recency_days,
       ROUND(AVG(frequency), 2)   AS avg_orders,
       ROUND(SUM(monetary), 2)    AS revenue,
       ROUND(100 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 2) AS revenue_share_pct
FROM labelled
GROUP BY rfm_segment
ORDER BY revenue DESC;

-- [Q25] Running (cumulative) revenue by month: how fast is the business compounding?
WITH monthly AS (
    SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS year_month_key, SUM(i.revenue) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
)
SELECT year_month_key,
       ROUND(revenue, 2) AS revenue,
       ROUND(SUM(revenue) OVER (ORDER BY year_month_key), 2) AS cumulative_revenue
FROM monthly
ORDER BY year_month_key;

-- [Q26] Seasonality: which calendar months are strongest? (average across all years)
WITH monthly AS (
    SELECT YEAR(o.order_date) AS order_year, MONTH(o.order_date) AS order_month, SUM(i.revenue) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY YEAR(o.order_date), MONTH(o.order_date)
)
SELECT order_month,
       ROUND(AVG(revenue), 2) AS avg_monthly_revenue,
       ROUND(AVG(revenue) / (SELECT AVG(revenue) FROM monthly), 2) AS seasonality_index
FROM monthly
GROUP BY order_month
ORDER BY order_month;

-- [Q27] Top 3 products per category by profit (RANK with PARTITION BY)
WITH prod AS (
    SELECT p.category, p.product_name, SUM(i.profit) AS profit, SUM(i.revenue) AS revenue
    FROM order_items i
    JOIN orders o   ON o.order_id = i.order_id
    JOIN products p ON p.product_id = i.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.category, p.product_id, p.product_name
),
ranked AS (
    SELECT category, product_name, ROUND(profit, 2) AS profit, ROUND(revenue, 2) AS revenue,
           RANK() OVER (PARTITION BY category ORDER BY profit DESC) AS profit_rank
    FROM prod
)
SELECT category, profit_rank, product_name, profit, revenue
FROM ranked
WHERE profit_rank <= 3
ORDER BY category, profit_rank;

-- [Q28] Pareto check: how many products generate 80% of revenue?
WITH prod AS (
    SELECT i.product_id, SUM(i.revenue) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY i.product_id
),
cum AS (
    SELECT product_id, revenue,
           -- share of revenue from all products ranked ABOVE this one (so the product that crosses 80% is counted)
           (SUM(revenue) OVER (ORDER BY revenue DESC, product_id) - revenue) / SUM(revenue) OVER () AS prev_cum_share
    FROM prod
)
SELECT COUNT(*) AS products_for_80pct_revenue,
       (SELECT COUNT(*) FROM prod) AS total_products,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM prod), 1) AS pct_of_catalogue
FROM cum
WHERE prev_cum_share < 0.80;

-- [Q29] Shipping performance by ship mode (NULL ship_days excluded from the average)
SELECT ship_mode,
       COUNT(*)                  AS orders,
       ROUND(AVG(ship_days), 2)  AS avg_ship_days
FROM orders
WHERE order_status <> 'Cancelled'
GROUP BY ship_mode
ORDER BY avg_ship_days;
