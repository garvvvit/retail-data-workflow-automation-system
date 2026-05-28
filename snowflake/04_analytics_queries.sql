USE DATABASE OLIST_RETAIL_DW;
USE SCHEMA ANALYTICS;
USE WAREHOUSE OLIST_WH;

-- Monthly revenue
SELECT
    d.year,
    d.month,
    ROUND(SUM(f.total_amount), 2) AS monthly_revenue
FROM FACT_ORDER_ITEMS f
JOIN DIM_DATE d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- Top product categories
SELECT
    p.product_category_name_english,
    ROUND(SUM(f.total_amount), 2) AS revenue
FROM FACT_ORDER_ITEMS f
JOIN DIM_PRODUCT p ON f.product_key = p.product_key
GROUP BY p.product_category_name_english
ORDER BY revenue DESC
LIMIT 10;

-- Payment method distribution
SELECT
    payment_type,
    COUNT(*) AS payment_records,
    ROUND(SUM(payment_value), 2) AS payment_value
FROM FACT_PAYMENTS
GROUP BY payment_type
ORDER BY payment_value DESC;
