-- 1. Monthly revenue trend
SELECT
    d.year,
    d.month,
    ROUND(SUM(f.total_amount), 2) AS monthly_revenue,
    COUNT(DISTINCT f.order_id) AS total_orders
FROM fact_order_items f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- 2. Top 10 product categories by revenue
SELECT
    p.product_category_name_english AS category,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    COUNT(DISTINCT f.order_id) AS orders
FROM fact_order_items f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.product_category_name_english
ORDER BY revenue DESC
LIMIT 10;

-- 3. State-wise revenue by customer location
SELECT
    c.customer_state,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    COUNT(DISTINCT f.order_id) AS orders
FROM fact_order_items f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.customer_state
ORDER BY revenue DESC;

-- 4. Seller performance
SELECT
    s.seller_state,
    s.seller_city,
    COUNT(DISTINCT f.order_id) AS orders,
    ROUND(SUM(f.total_amount), 2) AS revenue
FROM fact_order_items f
JOIN dim_seller s ON f.seller_key = s.seller_key
GROUP BY s.seller_state, s.seller_city
ORDER BY revenue DESC
LIMIT 20;

-- 5. Payment method distribution
SELECT
    payment_type,
    COUNT(*) AS payment_records,
    ROUND(SUM(payment_value), 2) AS total_payment_value
FROM fact_payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;

-- 6. Average delivery days by product category
SELECT
    p.product_category_name_english AS category,
    ROUND(AVG(f.delivery_days), 2) AS avg_delivery_days,
    COUNT(DISTINCT f.order_id) AS orders
FROM fact_order_items f
JOIN dim_product p ON f.product_key = p.product_key
WHERE f.delivery_days IS NOT NULL
GROUP BY p.product_category_name_english
ORDER BY avg_delivery_days DESC;

-- 7. Delayed order rate by state
SELECT
    c.customer_state,
    COUNT(*) AS order_items,
    SUM(f.is_delayed) AS delayed_items,
    ROUND(100 * SUM(f.is_delayed) / COUNT(*), 2) AS delayed_percentage
FROM fact_order_items f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.customer_state
ORDER BY delayed_percentage DESC;

-- 8. Order status distribution
SELECT
    s.order_status,
    COUNT(DISTINCT f.order_id) AS orders,
    ROUND(SUM(f.total_amount), 2) AS revenue
FROM fact_order_items f
JOIN dim_order_status s ON f.order_status_key = s.order_status_key
GROUP BY s.order_status
ORDER BY orders DESC;
