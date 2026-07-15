-- ============================================================
-- Business Intelligence Platform – E-commerce Analytics
-- File: BusinessQueries.sql
-- Database: ecommerce_bi
-- Total Queries: 55
-- Author: BI Analytics Team
-- Description: Comprehensive SQL analytical queries covering
--              revenue, customers, products, shipping, returns,
--              and advanced business KPIs.
-- ============================================================

USE ecommerce_bi;

-- ============================================================
-- SECTION 1: REVENUE & SALES ANALYSIS  (Queries 1-10)
-- ============================================================

-- Query 1: Total Overall Revenue
SELECT
    ROUND(SUM(total_amount), 2)  AS total_revenue,
    COUNT(DISTINCT order_id)     AS total_orders,
    ROUND(AVG(total_amount), 2)  AS avg_order_value
FROM order_items;

-- Query 2: Monthly Revenue Trend
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    COUNT(DISTINCT o.order_id)         AS total_orders,
    ROUND(SUM(oi.total_amount), 2)     AS monthly_revenue,
    ROUND(AVG(oi.total_amount), 2)     AS avg_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY month;

-- Query 3: Yearly Revenue Summary
SELECT
    YEAR(o.order_date)             AS year,
    COUNT(DISTINCT o.order_id)     AS total_orders,
    ROUND(SUM(oi.total_amount), 2) AS yearly_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY YEAR(o.order_date)
ORDER BY year;

-- Query 4: Revenue by Quarter
SELECT
    YEAR(o.order_date)             AS year,
    QUARTER(o.order_date)          AS quarter,
    ROUND(SUM(oi.total_amount), 2) AS quarterly_revenue,
    COUNT(DISTINCT o.order_id)     AS order_count
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY YEAR(o.order_date), QUARTER(o.order_date)
ORDER BY year, quarter;

-- Query 5: Revenue by Order Status
SELECT
    order_status,
    COUNT(DISTINCT o.order_id)     AS order_count,
    ROUND(SUM(oi.total_amount), 2) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY order_status
ORDER BY revenue DESC;

-- Query 6: Day of Week Revenue Pattern
SELECT
    DAYNAME(o.order_date)          AS day_of_week,
    COUNT(DISTINCT o.order_id)     AS order_count,
    ROUND(SUM(oi.total_amount), 2) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY DAYNAME(o.order_date), DAYOFWEEK(o.order_date)
ORDER BY DAYOFWEEK(o.order_date);

-- Query 7: Revenue by Payment Method
SELECT
    p.payment_method,
    COUNT(DISTINCT p.order_id)       AS order_count,
    ROUND(SUM(oi.total_amount), 2)   AS revenue,
    ROUND(SUM(oi.total_amount) * 100 / (SELECT SUM(total_amount) FROM order_items), 2) AS revenue_pct
FROM payments p
JOIN order_items oi ON oi.order_id = p.order_id
WHERE p.payment_status = 'Paid'
GROUP BY p.payment_method
ORDER BY revenue DESC;

-- Query 8: Average Discount by Category
SELECT
    pr.category,
    ROUND(AVG(oi.discount) * 100, 2) AS avg_discount_pct,
    ROUND(SUM(oi.total_amount), 2)   AS total_revenue
FROM order_items oi
JOIN products pr ON pr.product_id = oi.product_id
GROUP BY pr.category
ORDER BY avg_discount_pct DESC;

-- Query 9: Monthly Revenue Growth Rate (MoM %)
WITH monthly AS (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        ROUND(SUM(oi.total_amount), 2)     AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
)
SELECT
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month)                                       AS prev_revenue,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) /
          NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 2)           AS mom_growth_pct
FROM monthly
ORDER BY month;

-- Query 10: Revenue Contribution by State (Top 10)
SELECT
    c.state,
    COUNT(DISTINCT o.order_id)     AS order_count,
    ROUND(SUM(oi.total_amount), 2) AS revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.state
ORDER BY revenue DESC
LIMIT 10;


-- ============================================================
-- SECTION 2: CUSTOMER ANALYSIS  (Queries 11-20)
-- ============================================================

-- Query 11: Total Unique Customers Who Ordered
SELECT COUNT(DISTINCT customer_id) AS active_customers
FROM orders;

-- Query 12: Top 10 Customers by Lifetime Revenue
SELECT
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.city,
    c.state,
    COUNT(DISTINCT o.order_id)             AS total_orders,
    ROUND(SUM(oi.total_amount), 2)         AS lifetime_value
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.customer_id, customer_name, c.city, c.state
ORDER BY lifetime_value DESC
LIMIT 10;

-- Query 13: Customer Lifetime Value (CLV) Segments
WITH clv AS (
    SELECT
        o.customer_id,
        ROUND(SUM(oi.total_amount), 2) AS total_spend
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
)
SELECT
    CASE
        WHEN total_spend >= 5000  THEN 'Platinum'
        WHEN total_spend >= 2500  THEN 'Gold'
        WHEN total_spend >= 1000  THEN 'Silver'
        ELSE 'Bronze'
    END                   AS clv_segment,
    COUNT(customer_id)    AS customer_count,
    ROUND(AVG(total_spend), 2) AS avg_spend
FROM clv
GROUP BY clv_segment
ORDER BY avg_spend DESC;

-- Query 14: Repeat vs One-Time Customers
SELECT
    CASE
        WHEN order_count > 1 THEN 'Repeat Customer'
        ELSE 'One-Time Buyer'
    END         AS customer_type,
    COUNT(*)    AS customer_count
FROM (
    SELECT customer_id, COUNT(order_id) AS order_count
    FROM orders
    WHERE order_status = 'Completed'
    GROUP BY customer_id
) t
GROUP BY customer_type;

-- Query 15: Customer Retention Rate by Year
WITH yearly_customers AS (
    SELECT
        customer_id,
        YEAR(order_date) AS yr
    FROM orders
    WHERE order_status = 'Completed'
    GROUP BY customer_id, YEAR(order_date)
)
SELECT
    a.yr                       AS year,
    COUNT(DISTINCT a.customer_id) AS total_customers,
    COUNT(DISTINCT b.customer_id) AS returning_customers,
    ROUND(COUNT(DISTINCT b.customer_id) * 100.0 / COUNT(DISTINCT a.customer_id), 2) AS retention_rate_pct
FROM yearly_customers a
LEFT JOIN yearly_customers b
    ON a.customer_id = b.customer_id AND b.yr = a.yr + 1
GROUP BY a.yr
ORDER BY a.yr;

-- Query 16: Average Orders Per Customer
SELECT
    ROUND(COUNT(order_id) / COUNT(DISTINCT customer_id), 2) AS avg_orders_per_customer
FROM orders
WHERE order_status = 'Completed';

-- Query 17: Customer Age Group Analysis
SELECT
    CASE
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 45 THEN '36-45'
        WHEN age BETWEEN 46 AND 55 THEN '46-55'
        ELSE '56+'
    END                                     AS age_group,
    COUNT(DISTINCT c.customer_id)           AS customer_count,
    COUNT(DISTINCT o.order_id)              AS total_orders,
    ROUND(SUM(oi.total_amount), 2)          AS total_revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY age_group
ORDER BY age_group;

-- Query 18: Customer Gender Revenue Split
SELECT
    c.gender,
    COUNT(DISTINCT c.customer_id)  AS customer_count,
    ROUND(SUM(oi.total_amount), 2) AS total_revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.gender;

-- Query 19: New Customers by Month (First Order)
SELECT
    DATE_FORMAT(first_order, '%Y-%m') AS month,
    COUNT(customer_id)                AS new_customers
FROM (
    SELECT customer_id, MIN(order_date) AS first_order
    FROM orders
    GROUP BY customer_id
) t
GROUP BY DATE_FORMAT(first_order, '%Y-%m')
ORDER BY month;

-- Query 20: Churned Customers (No Orders in Last 6 Months)
SELECT COUNT(DISTINCT customer_id) AS churned_customers
FROM customers
WHERE customer_id NOT IN (
    SELECT DISTINCT customer_id
    FROM orders
    WHERE order_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
);


-- ============================================================
-- SECTION 3: PRODUCT & CATEGORY ANALYSIS  (Queries 21-30)
-- ============================================================

-- Query 21: Top 10 Best-Selling Products by Revenue
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    SUM(oi.quantity)               AS units_sold,
    ROUND(SUM(oi.total_amount), 2) AS revenue
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category, p.brand
ORDER BY revenue DESC
LIMIT 10;

-- Query 22: Revenue and Profit by Category
SELECT
    p.category,
    SUM(oi.quantity)                                              AS units_sold,
    ROUND(SUM(oi.total_amount), 2)                               AS total_revenue,
    ROUND(SUM(oi.quantity * p.cost_price), 2)                    AS total_cost,
    ROUND(SUM(oi.total_amount) - SUM(oi.quantity * p.cost_price), 2) AS gross_profit,
    ROUND((SUM(oi.total_amount) - SUM(oi.quantity * p.cost_price)) /
          NULLIF(SUM(oi.total_amount), 0) * 100, 2)              AS profit_margin_pct
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY p.category
ORDER BY gross_profit DESC;

-- Query 23: Sub-Category Revenue Breakdown
SELECT
    p.category,
    p.sub_category,
    ROUND(SUM(oi.total_amount), 2) AS revenue,
    SUM(oi.quantity)               AS units_sold
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY p.category, p.sub_category
ORDER BY p.category, revenue DESC;

-- Query 24: Top 10 Products by Units Sold
SELECT
    p.product_name,
    p.category,
    SUM(oi.quantity) AS units_sold
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_name, p.category
ORDER BY units_sold DESC
LIMIT 10;

-- Query 25: Brand-wise Revenue Analysis
SELECT
    p.brand,
    p.category,
    ROUND(SUM(oi.total_amount), 2) AS revenue,
    SUM(oi.quantity)               AS units_sold
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY p.brand, p.category
ORDER BY revenue DESC
LIMIT 20;

-- Query 26: Product Performance Ranking with Window Functions
SELECT
    p.product_name,
    p.category,
    ROUND(SUM(oi.total_amount), 2) AS revenue,
    RANK() OVER (PARTITION BY p.category ORDER BY SUM(oi.total_amount) DESC) AS category_rank
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_name, p.category
ORDER BY p.category, category_rank
LIMIT 50;

-- Query 27: Average Selling Price vs Cost Price by Category
SELECT
    category,
    ROUND(AVG(cost_price), 2)    AS avg_cost_price,
    ROUND(AVG(selling_price), 2) AS avg_selling_price,
    ROUND(AVG(selling_price - cost_price), 2) AS avg_margin_per_unit
FROM products
GROUP BY category
ORDER BY avg_margin_per_unit DESC;

-- Query 28: Least-Selling Products (Bottom 10)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    COALESCE(SUM(oi.quantity), 0) AS units_sold
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
LEFT JOIN orders o ON o.order_id = oi.order_id AND o.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY units_sold ASC
LIMIT 10;

-- Query 29: Category Revenue % Contribution
SELECT
    p.category,
    ROUND(SUM(oi.total_amount), 2) AS revenue,
    ROUND(SUM(oi.total_amount) * 100 / (SELECT SUM(total_amount) FROM order_items), 2) AS revenue_share_pct
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- Query 30: Products with High Discount (Avg Discount > 10%)
SELECT
    p.product_name,
    p.category,
    ROUND(AVG(oi.discount) * 100, 2) AS avg_discount_pct,
    ROUND(SUM(oi.total_amount), 2)   AS revenue
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY p.product_name, p.category
HAVING AVG(oi.discount) > 0.10
ORDER BY avg_discount_pct DESC
LIMIT 10;


-- ============================================================
-- SECTION 4: REGIONAL ANALYSIS  (Queries 31-35)
-- ============================================================

-- Query 31: Revenue by State
SELECT
    c.state,
    COUNT(DISTINCT o.order_id)     AS total_orders,
    COUNT(DISTINCT c.customer_id)  AS unique_customers,
    ROUND(SUM(oi.total_amount), 2) AS revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.state
ORDER BY revenue DESC;

-- Query 32: Revenue by City (Top 15)
SELECT
    c.city,
    c.state,
    ROUND(SUM(oi.total_amount), 2) AS revenue,
    COUNT(DISTINCT o.order_id)     AS order_count
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.city, c.state
ORDER BY revenue DESC
LIMIT 15;

-- Query 33: State-wise Average Order Value
SELECT
    c.state,
    ROUND(AVG(order_totals.order_total), 2) AS avg_order_value
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN (
    SELECT order_id, SUM(total_amount) AS order_total
    FROM order_items
    GROUP BY order_id
) order_totals ON order_totals.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.state
ORDER BY avg_order_value DESC;

-- Query 34: Top Category per State
WITH state_category AS (
    SELECT
        c.state,
        p.category,
        ROUND(SUM(oi.total_amount), 2) AS revenue,
        RANK() OVER (PARTITION BY c.state ORDER BY SUM(oi.total_amount) DESC) AS rnk
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY c.state, p.category
)
SELECT state, category, revenue
FROM state_category
WHERE rnk = 1
ORDER BY revenue DESC;

-- Query 35: State Revenue Growth Year-over-Year
WITH state_year AS (
    SELECT
        c.state,
        YEAR(o.order_date)             AS yr,
        ROUND(SUM(oi.total_amount), 2) AS revenue
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY c.state, YEAR(o.order_date)
)
SELECT
    state,
    yr,
    revenue,
    LAG(revenue) OVER (PARTITION BY state ORDER BY yr) AS prev_yr_revenue,
    ROUND((revenue - LAG(revenue) OVER (PARTITION BY state ORDER BY yr)) /
          NULLIF(LAG(revenue) OVER (PARTITION BY state ORDER BY yr), 0) * 100, 2) AS yoy_growth_pct
FROM state_year
ORDER BY state, yr;


-- ============================================================
-- SECTION 5: SHIPPING ANALYSIS  (Queries 36-42)
-- ============================================================

-- Query 36: Shipping Mode Usage and Revenue
SELECT
    s.shipping_mode,
    COUNT(DISTINCT s.order_id)     AS order_count,
    ROUND(SUM(s.shipping_cost), 2) AS total_shipping_revenue,
    ROUND(AVG(s.shipping_cost), 2) AS avg_shipping_cost
FROM shipping s
GROUP BY s.shipping_mode
ORDER BY order_count DESC;

-- Query 37: Average Delivery Days by Shipping Mode
SELECT
    shipping_mode,
    ROUND(AVG(DATEDIFF(delivery_date, ship_date)), 1) AS avg_delivery_days,
    MIN(DATEDIFF(delivery_date, ship_date))            AS min_days,
    MAX(DATEDIFF(delivery_date, ship_date))            AS max_days
FROM shipping
GROUP BY shipping_mode
ORDER BY avg_delivery_days;

-- Query 38: Orders Delivered Late (> 5 Days)
SELECT COUNT(*) AS late_deliveries
FROM shipping
WHERE DATEDIFF(delivery_date, ship_date) > 5;

-- Query 39: Late Delivery Rate by Shipping Mode
SELECT
    shipping_mode,
    COUNT(*)                                                                 AS total_shipments,
    SUM(CASE WHEN DATEDIFF(delivery_date, ship_date) > 5 THEN 1 ELSE 0 END) AS late_count,
    ROUND(SUM(CASE WHEN DATEDIFF(delivery_date, ship_date) > 5 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS late_rate_pct
FROM shipping
GROUP BY shipping_mode
ORDER BY late_rate_pct DESC;

-- Query 40: Average Days from Order to Shipment
SELECT
    ROUND(AVG(DATEDIFF(s.ship_date, o.order_date)), 1) AS avg_days_to_ship
FROM orders o
JOIN shipping s ON s.order_id = o.order_id;

-- Query 41: Monthly Shipping Volume
SELECT
    DATE_FORMAT(ship_date, '%Y-%m') AS month,
    COUNT(*)                        AS shipments,
    ROUND(SUM(shipping_cost), 2)    AS shipping_revenue
FROM shipping
GROUP BY DATE_FORMAT(ship_date, '%Y-%m')
ORDER BY month;

-- Query 42: Top States by Shipping Cost
SELECT
    c.state,
    ROUND(SUM(s.shipping_cost), 2) AS total_shipping_cost,
    COUNT(DISTINCT s.order_id)     AS shipments
FROM shipping s
JOIN orders o ON o.order_id = s.order_id
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY c.state
ORDER BY total_shipping_cost DESC
LIMIT 10;


-- ============================================================
-- SECTION 6: RETURNS ANALYSIS  (Queries 43-48)
-- ============================================================

-- Query 43: Total Returns and Refund Value
SELECT
    COUNT(return_id)           AS total_returns,
    ROUND(SUM(refund_amount), 2) AS total_refunds
FROM returns;

-- Query 44: Return Rate Overall
SELECT
    (SELECT COUNT(*) FROM returns)                          AS total_returns,
    (SELECT COUNT(*) FROM orders)                           AS total_orders,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders), 2) AS return_rate_pct
FROM returns;

-- Query 45: Top Return Reasons
SELECT
    return_reason,
    COUNT(return_id)             AS return_count,
    ROUND(SUM(refund_amount), 2) AS refund_value
FROM returns
GROUP BY return_reason
ORDER BY return_count DESC;

-- Query 46: Return Rate by Category
SELECT
    p.category,
    COUNT(r.return_id)                                AS return_count,
    ROUND(COUNT(r.return_id) * 100.0 / COUNT(DISTINCT oi.order_id), 2) AS return_rate_pct,
    ROUND(SUM(r.refund_amount), 2)                   AS total_refunds
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN returns r ON r.order_id = oi.order_id
GROUP BY p.category
ORDER BY return_rate_pct DESC;

-- Query 47: Monthly Return Trend
SELECT
    DATE_FORMAT(return_date, '%Y-%m') AS month,
    COUNT(return_id)                  AS returns,
    ROUND(SUM(refund_amount), 2)      AS refund_value
FROM returns
GROUP BY DATE_FORMAT(return_date, '%Y-%m')
ORDER BY month;

-- Query 48: Customers with Highest Returns
SELECT
    o.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    COUNT(r.return_id)                     AS return_count,
    ROUND(SUM(r.refund_amount), 2)         AS total_refunds
FROM returns r
JOIN orders o ON o.order_id = r.order_id
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY o.customer_id, customer_name
ORDER BY return_count DESC
LIMIT 10;


-- ============================================================
-- SECTION 7: ADVANCED ANALYTICS  (Queries 49-55)
-- ============================================================

-- Query 49: RFM Analysis (Recency, Frequency, Monetary)
WITH rfm_raw AS (
    SELECT
        o.customer_id,
        DATEDIFF(CURDATE(), MAX(o.order_date))       AS recency_days,
        COUNT(DISTINCT o.order_id)                   AS frequency,
        ROUND(SUM(oi.total_amount), 2)               AS monetary
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
),
rfm_scored AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency)         AS f_score,
        NTILE(5) OVER (ORDER BY monetary)          AS m_score
    FROM rfm_raw
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    (r_score + f_score + m_score)                  AS rfm_total,
    CASE
        WHEN (r_score + f_score + m_score) >= 13 THEN 'Champion'
        WHEN (r_score + f_score + m_score) >= 10 THEN 'Loyal'
        WHEN (r_score + f_score + m_score) >= 7  THEN 'At Risk'
        ELSE 'Lost'
    END                                            AS rfm_segment
FROM rfm_scored
ORDER BY rfm_total DESC
LIMIT 50;

-- Query 50: Running Total Revenue (Cumulative)
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m')                            AS month,
    ROUND(SUM(oi.total_amount), 2)                                AS monthly_revenue,
    ROUND(SUM(SUM(oi.total_amount)) OVER (ORDER BY DATE_FORMAT(o.order_date, '%Y-%m')), 2) AS cumulative_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY month;

-- Query 51: Payment Failure Analysis
SELECT
    payment_method,
    COUNT(CASE WHEN payment_status = 'Failed' THEN 1 END)  AS failed_count,
    COUNT(*)                                                AS total_attempts,
    ROUND(COUNT(CASE WHEN payment_status = 'Failed' THEN 1 END) * 100.0 / COUNT(*), 2) AS failure_rate_pct
FROM payments
GROUP BY payment_method
ORDER BY failure_rate_pct DESC;

-- Query 52: Moving Average Revenue (3-Month)
WITH monthly_rev AS (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        ROUND(SUM(oi.total_amount), 2)     AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
)
SELECT
    month,
    revenue,
    ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3m
FROM monthly_rev
ORDER BY month;

-- Query 53: Customer Cohort Revenue (First Order Month)
WITH cohort AS (
    SELECT
        customer_id,
        DATE_FORMAT(MIN(order_date), '%Y-%m') AS cohort_month
    FROM orders
    GROUP BY customer_id
)
SELECT
    c.cohort_month,
    DATE_FORMAT(o.order_date, '%Y-%m')    AS order_month,
    COUNT(DISTINCT o.customer_id)         AS customers,
    ROUND(SUM(oi.total_amount), 2)        AS revenue
FROM cohort c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.cohort_month, DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY c.cohort_month, order_month
LIMIT 100;

-- Query 54: Revenue Dense Rank per Category per Month
SELECT
    p.category,
    DATE_FORMAT(o.order_date, '%Y-%m')           AS month,
    ROUND(SUM(oi.total_amount), 2)               AS revenue,
    DENSE_RANK() OVER (PARTITION BY p.category ORDER BY SUM(oi.total_amount) DESC) AS monthly_rank
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.category, DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY p.category, monthly_rank
LIMIT 80;

-- Query 55: Executive Dashboard Summary KPIs
SELECT
    (SELECT ROUND(SUM(total_amount), 2) FROM order_items
     JOIN orders o ON o.order_id = order_items.order_id
     WHERE o.order_status = 'Completed')                          AS total_revenue,
    (SELECT COUNT(*) FROM orders WHERE order_status = 'Completed') AS completed_orders,
    (SELECT COUNT(DISTINCT customer_id) FROM orders)              AS total_customers,
    (SELECT COUNT(*) FROM products)                               AS total_products,
    (SELECT ROUND(AVG(total_amount), 2) FROM order_items
     JOIN orders o ON o.order_id = order_items.order_id
     WHERE o.order_status = 'Completed')                          AS avg_order_value,
    (SELECT COUNT(*) FROM returns)                                AS total_returns,
    (SELECT ROUND(SUM(refund_amount), 2) FROM returns)            AS total_refunds,
    (SELECT ROUND(AVG(DATEDIFF(delivery_date, ship_date)), 1)
     FROM shipping)                                               AS avg_delivery_days;
