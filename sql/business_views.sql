-- Business Views for BI and reporting dashboards.
USE ecommerce_bi;

CREATE OR REPLACE VIEW vw_sales_summary AS
SELECT
    o.order_id,
    o.order_date,
    c.customer_id,
    c.city,
    c.state,
    SUM(oi.total_amount) AS total_revenue,
    SUM(oi.total_amount - p.amount) AS estimated_profit
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
LEFT JOIN (
    SELECT order_id, SUM(total_amount) AS amount
    FROM order_items
    GROUP BY order_id
) p ON p.order_id = o.order_id
GROUP BY o.order_id, o.order_date, c.customer_id, c.city, c.state;

CREATE OR REPLACE VIEW vw_customer_summary AS
SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    c.city,
    c.state,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(oi.total_amount), 2) AS total_spend
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
LEFT JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.customer_id, c.first_name, c.last_name, c.city, c.state;

CREATE OR REPLACE VIEW vw_product_summary AS
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    p.brand,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.total_amount), 2) AS total_sales
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category, p.sub_category, p.brand;

CREATE OR REPLACE VIEW vw_region_sales AS
SELECT
    c.state,
    c.country,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(oi.total_amount), 2) AS total_revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.state, c.country;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS month,
    COUNT(order_id) AS total_orders,
    ROUND(SUM(order_total), 2) AS monthly_revenue
FROM (
    SELECT
        o.order_id,
        o.order_date,
        SUM(oi.total_amount) AS order_total
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.order_id, o.order_date
) t
GROUP BY DATE_FORMAT(order_date, '%Y-%m');

CREATE OR REPLACE VIEW vw_payment_summary AS
SELECT
    payment_method,
    payment_status,
    COUNT(payment_id) AS payment_count,
    ROUND(SUM(CASE WHEN payment_status = 'Paid' THEN 1 ELSE 0 END), 0) AS paid_count
FROM payments
GROUP BY payment_method, payment_status;
