-- =====================================================================
-- schema.sql
-- Ecommerce Data Warehouse Schema (MySQL 8.0+)
-- =====================================================================

CREATE DATABASE IF NOT EXISTS ecommerce_dw
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE ecommerce_dw;

-- ---------------------------------------------------------------
-- Dimension: Customers
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS dim_customers;
CREATE TABLE dim_customers (
    customer_id     INT PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    city            VARCHAR(80),
    country         VARCHAR(80),
    segment         VARCHAR(30),
    signup_date     DATE,
    INDEX idx_customer_country (country),
    INDEX idx_customer_segment (segment)
);

-- ---------------------------------------------------------------
-- Dimension: Products
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS dim_products;
CREATE TABLE dim_products (
    product_id      INT PRIMARY KEY,
    product_name    VARCHAR(150) NOT NULL,
    category        VARCHAR(60),
    unit_price      DECIMAL(10,2) NOT NULL,
    unit_cost       DECIMAL(10,2) NOT NULL,
    supplier_id     INT,
    INDEX idx_product_category (category)
);

-- ---------------------------------------------------------------
-- Fact: Orders (order header)
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS fact_orders;
CREATE TABLE fact_orders (
    order_id        INT PRIMARY KEY,
    customer_id     INT NOT NULL,
    order_date      DATETIME NOT NULL,
    status          VARCHAR(20),
    channel         VARCHAR(20),
    order_total     DECIMAL(12,2),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id)
        REFERENCES dim_customers(customer_id),
    INDEX idx_orders_date (order_date),
    INDEX idx_orders_status (status)
);

-- ---------------------------------------------------------------
-- Fact: Order Items (order line detail — grain = 1 product per order)
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS fact_order_items;
CREATE TABLE fact_order_items (
    order_item_id   INT PRIMARY KEY,
    order_id        INT NOT NULL,
    product_id      INT NOT NULL,
    quantity        INT NOT NULL,
    discount_pct    DECIMAL(5,2) DEFAULT 0,
    line_total      DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_items_order FOREIGN KEY (order_id)
        REFERENCES fact_orders(order_id),
    CONSTRAINT fk_items_product FOREIGN KEY (product_id)
        REFERENCES dim_products(product_id),
    INDEX idx_items_product (product_id)
);

-- ---------------------------------------------------------------
-- Fact: Payments
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS fact_payments;
CREATE TABLE fact_payments (
    payment_id      INT PRIMARY KEY,
    order_id        INT NOT NULL,
    payment_method  VARCHAR(30),
    amount          DECIMAL(12,2),
    payment_date    DATETIME,
    payment_status  VARCHAR(20),
    CONSTRAINT fk_payments_order FOREIGN KEY (order_id)
        REFERENCES fact_orders(order_id),
    INDEX idx_payments_method (payment_method)
);

-- ---------------------------------------------------------------
-- Optional: Date dimension (handy for Power BI time intelligence)
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date (
    date_key        DATE PRIMARY KEY,
    day             TINYINT,
    month           TINYINT,
    month_name      VARCHAR(10),
    quarter         TINYINT,
    year            SMALLINT,
    day_of_week     VARCHAR(10),
    is_weekend      TINYINT
);
