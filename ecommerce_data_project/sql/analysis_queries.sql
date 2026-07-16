-- =====================================================================
-- analysis_queries.sql
-- Business analysis queries against ecommerce_dw
-- Use these directly in MySQL Workbench, or as Power BI "Get Data > SQL"
-- custom queries / views.
-- =====================================================================
USE ecommerce_dw;

-- 1. Monthly revenue trend
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
    COUNT(DISTINCT o.order_id)          AS total_orders,
    ROUND(SUM(o.order_total), 2)        AS total_revenue
FROM fact_orders o
WHERE o.status = 'Completed'
GROUP BY order_month
ORDER BY order_month;

-- 2. Revenue and profit by product category
SELECT
    p.category,
    ROUND(SUM(oi.line_total), 2)                                   AS revenue,
    ROUND(SUM((oi.line_total) - (p.unit_cost * oi.quantity)), 2)   AS profit,
    SUM(oi.quantity)                                               AS units_sold
FROM fact_order_items oi
JOIN dim_products p   ON p.product_id = oi.product_id
JOIN fact_orders o    ON o.order_id = oi.order_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;

-- 3. Top 10 best-selling products
SELECT
    p.product_name,
    p.category,
    SUM(oi.quantity)             AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS revenue
FROM fact_order_items oi
JOIN dim_products p ON p.product_id = oi.product_id
JOIN fact_orders o  ON o.order_id = oi.order_id
WHERE o.status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- 4. Customer segmentation by total spend (simple tiering)
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)     AS customers,
    ROUND(SUM(o.order_total), 2)      AS total_revenue,
    ROUND(AVG(o.order_total), 2)      AS avg_order_value
FROM fact_orders o
JOIN dim_customers c ON c.customer_id = o.customer_id
WHERE o.status = 'Completed'
GROUP BY c.segment
ORDER BY total_revenue DESC;

-- 5. Order status funnel (completed / cancelled / returned / pending)
SELECT
    status,
    COUNT(*)                                             AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)    AS pct_of_total
FROM fact_orders
GROUP BY status
ORDER BY order_count DESC;

-- 6. Revenue by sales channel
SELECT
    channel,
    COUNT(*)                     AS orders,
    ROUND(SUM(order_total), 2)   AS revenue
FROM fact_orders
WHERE status = 'Completed'
GROUP BY channel
ORDER BY revenue DESC;

-- 7. Top 10 customers by lifetime value
SELECT
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.country,
    COUNT(o.order_id)              AS total_orders,
    ROUND(SUM(o.order_total), 2)   AS lifetime_value
FROM fact_orders o
JOIN dim_customers c ON c.customer_id = o.customer_id
WHERE o.status = 'Completed'
GROUP BY c.customer_id, customer_name, c.country
ORDER BY lifetime_value DESC
LIMIT 10;

-- 8. Payment method distribution
SELECT
    payment_method,
    COUNT(*)                     AS transactions,
    ROUND(SUM(amount), 2)        AS total_amount,
    payment_status
FROM fact_payments
GROUP BY payment_method, payment_status
ORDER BY total_amount DESC;

-- 9. Cohort-style monthly new-customer trend
SELECT
    DATE_FORMAT(signup_date, '%Y-%m') AS signup_month,
    COUNT(*)                          AS new_customers
FROM dim_customers
GROUP BY signup_month
ORDER BY signup_month;

-- 10. Average discount impact on revenue by category
SELECT
    p.category,
    ROUND(AVG(oi.discount_pct), 2)  AS avg_discount_pct,
    ROUND(SUM(oi.line_total), 2)    AS net_revenue
FROM fact_order_items oi
JOIN dim_products p ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY avg_discount_pct DESC;

-- 11. VIEW: pre-aggregated order summary (handy single source for Power BI)
CREATE OR REPLACE VIEW vw_order_summary AS
SELECT
    o.order_id,
    o.order_date,
    o.status,
    o.channel,
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.segment,
    c.country,
    o.order_total
FROM fact_orders o
JOIN dim_customers c ON c.customer_id = o.customer_id;
