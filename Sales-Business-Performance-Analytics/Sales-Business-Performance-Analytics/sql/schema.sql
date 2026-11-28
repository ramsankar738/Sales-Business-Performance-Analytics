-- =====================================================================
-- schema.sql  |  Sales & Business Performance Analytics (SYNTHETIC data)
-- Target: MySQL 8.0+ (window functions and CTEs are required later)
-- =====================================================================
-- HOW TO RUN (from the PROJECT ROOT so the relative CSV paths resolve):
--
--   1. Generate the cleaned CSVs first:
--          python python/data_cleaning.py
--
--   2. Start the MySQL client with LOCAL INFILE enabled:
--          mysql --local-infile=1 -u <user> -p
--
--   3. Inside the client, run this file:
--          SOURCE sql/schema.sql;
--
--   If you see "ERROR 3948 / 2068: Loading local data is disabled", enable it on the server:
--          SET GLOBAL local_infile = 1;
--   Alternative with no command line: MySQL Workbench -> right-click each table ->
--   "Table Data Import Wizard" -> choose the matching file in data/processed/.
--
-- The tables are loaded from the CLEANED files (data/processed/*_clean.csv)
-- so primary keys and foreign keys are guaranteed to be valid.
-- =====================================================================

DROP DATABASE IF EXISTS sales_analytics;
CREATE DATABASE sales_analytics CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sales_analytics;

-- ---------------------------------------------------------------------
-- Dimension: customers
-- ---------------------------------------------------------------------
CREATE TABLE customers (
    customer_id    VARCHAR(10)  NOT NULL,
    customer_name  VARCHAR(100) NOT NULL,
    segment        VARCHAR(20)  NOT NULL,   -- Consumer | Corporate | Home Office
    region         VARCHAR(20)  NOT NULL,   -- West | North | South | East | Central
    state          VARCHAR(50)  NOT NULL,
    city           VARCHAR(50)  NOT NULL,   -- 'Unknown' where missing in raw data
    signup_date    DATE NULL,               -- NULL where missing in raw data
    PRIMARY KEY (customer_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Dimension: products
-- ---------------------------------------------------------------------
CREATE TABLE products (
    product_id     VARCHAR(10)   NOT NULL,
    product_name   VARCHAR(100)  NOT NULL,
    category       VARCHAR(30)   NOT NULL,  -- Technology | Furniture | Office Supplies
    sub_category   VARCHAR(30)   NOT NULL,
    unit_cost      DECIMAL(12,2) NOT NULL,
    list_price     DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (product_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Fact (header): orders
-- ---------------------------------------------------------------------
CREATE TABLE orders (
    order_id        VARCHAR(10) NOT NULL,
    customer_id     VARCHAR(10) NOT NULL,
    order_date      DATE        NOT NULL,
    ship_date       DATE NULL,              -- NULL where raw ship_date was before order_date
    ship_mode       VARCHAR(20) NOT NULL,
    payment_method  VARCHAR(30) NOT NULL,   -- 'Unknown' where missing in raw data
    order_status    VARCHAR(15) NOT NULL,   -- Completed | Returned | Cancelled
    ship_days       INT NULL,
    PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    INDEX idx_orders_date (order_date),
    INDEX idx_orders_customer (customer_id),
    INDEX idx_orders_status (order_status)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Fact (lines): order_items
--   revenue = quantity * unit_price * (1 - discount)
--   cost    = quantity * products.unit_cost
--   profit  = revenue - cost
-- ---------------------------------------------------------------------
CREATE TABLE order_items (
    order_item_id  VARCHAR(10)   NOT NULL,
    order_id       VARCHAR(10)   NOT NULL,
    product_id     VARCHAR(10)   NOT NULL,
    quantity       INT           NOT NULL,
    unit_price     DECIMAL(12,2) NOT NULL,
    discount       DECIMAL(4,2)  NOT NULL,  -- 0.00 to 0.80 (share of list price)
    revenue        DECIMAL(14,2) NOT NULL,
    cost           DECIMAL(14,2) NOT NULL,
    profit         DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (order_item_id),
    CONSTRAINT fk_items_order   FOREIGN KEY (order_id)   REFERENCES orders (order_id),
    CONSTRAINT fk_items_product FOREIGN KEY (product_id) REFERENCES products (product_id),
    INDEX idx_items_order (order_id),
    INDEX idx_items_product (product_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Data loading (paths are relative to where you started the mysql client)
-- Empty strings in nullable columns are converted to NULL with NULLIF.
-- ---------------------------------------------------------------------
LOAD DATA LOCAL INFILE 'data/processed/customers_clean.csv'
INTO TABLE customers
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(customer_id, customer_name, segment, region, state, city, @signup_date)
SET signup_date = NULLIF(@signup_date, '');

LOAD DATA LOCAL INFILE 'data/processed/products_clean.csv'
INTO TABLE products
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(product_id, product_name, category, sub_category, unit_cost, list_price);

LOAD DATA LOCAL INFILE 'data/processed/orders_clean.csv'
INTO TABLE orders
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(order_id, customer_id, order_date, @ship_date, ship_mode, payment_method, order_status, @ship_days)
SET ship_date = NULLIF(@ship_date, ''),
    ship_days = NULLIF(@ship_days, '');

LOAD DATA LOCAL INFILE 'data/processed/order_items_clean.csv'
INTO TABLE order_items
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(order_item_id, order_id, product_id, quantity, unit_price, discount, revenue, cost, profit);

-- ---------------------------------------------------------------------
-- Quick load check: row counts should match the "Clean rows" table in
-- reports/Data_Cleaning_Log.md (2,000 / 102 / 21,740 / 46,514 for the shipped seed).
-- ---------------------------------------------------------------------
SELECT 'customers'   AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products',    COUNT(*) FROM products
UNION ALL SELECT 'orders',      COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;
