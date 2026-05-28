USE DATABASE OLIST_RETAIL_DW;
USE WAREHOUSE OLIST_WH;

CREATE OR REPLACE TABLE ANALYTICS.DIM_CUSTOMER AS
SELECT
    ROW_NUMBER() OVER (ORDER BY customer_id) AS customer_key,
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    LOWER(TRIM(customer_city)) AS customer_city,
    UPPER(TRIM(customer_state)) AS customer_state
FROM RAW.OLIST_CUSTOMERS;

CREATE OR REPLACE TABLE ANALYTICS.DIM_PRODUCT AS
SELECT
    ROW_NUMBER() OVER (ORDER BY p.product_id) AS product_key,
    p.product_id,
    COALESCE(p.product_category_name, 'unknown') AS product_category_name,
    COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS product_category_name_english,
    COALESCE(p.product_weight_g, 0) AS product_weight_g,
    COALESCE(p.product_length_cm, 0) AS product_length_cm,
    COALESCE(p.product_height_cm, 0) AS product_height_cm,
    COALESCE(p.product_width_cm, 0) AS product_width_cm
FROM RAW.OLIST_PRODUCTS p
LEFT JOIN RAW.PRODUCT_CATEGORY_TRANSLATION t
    ON p.product_category_name = t.product_category_name;

CREATE OR REPLACE TABLE ANALYTICS.DIM_SELLER AS
SELECT
    ROW_NUMBER() OVER (ORDER BY seller_id) AS seller_key,
    seller_id,
    seller_zip_code_prefix,
    LOWER(TRIM(seller_city)) AS seller_city,
    UPPER(TRIM(seller_state)) AS seller_state
FROM RAW.OLIST_SELLERS;

CREATE OR REPLACE TABLE ANALYTICS.DIM_ORDER_STATUS AS
SELECT
    ROW_NUMBER() OVER (ORDER BY order_status) AS order_status_key,
    order_status
FROM (SELECT DISTINCT order_status FROM RAW.OLIST_ORDERS);

CREATE OR REPLACE TABLE ANALYTICS.DIM_DATE AS
WITH dates AS (
    SELECT DATE(order_purchase_timestamp) AS full_date FROM RAW.OLIST_ORDERS WHERE order_purchase_timestamp IS NOT NULL
    UNION
    SELECT DATE(order_approved_at) FROM RAW.OLIST_ORDERS WHERE order_approved_at IS NOT NULL
    UNION
    SELECT DATE(order_delivered_customer_date) FROM RAW.OLIST_ORDERS WHERE order_delivered_customer_date IS NOT NULL
    UNION
    SELECT DATE(order_estimated_delivery_date) FROM RAW.OLIST_ORDERS WHERE order_estimated_delivery_date IS NOT NULL
)
SELECT
    TO_NUMBER(TO_CHAR(full_date, 'YYYYMMDD')) AS date_key,
    full_date,
    DAY(full_date) AS day,
    MONTH(full_date) AS month,
    MONTHNAME(full_date) AS month_name,
    QUARTER(full_date) AS quarter,
    YEAR(full_date) AS year,
    DAYNAME(full_date) AS day_of_week
FROM dates;

CREATE OR REPLACE TABLE ANALYTICS.FACT_ORDER_ITEMS AS
SELECT
    ROW_NUMBER() OVER (ORDER BY oi.order_id, oi.order_item_id) AS order_item_key,
    oi.order_id,
    oi.order_item_id,
    c.customer_key,
    p.product_key,
    s.seller_key,
    d.date_key,
    os.order_status_key,
    oi.price,
    oi.freight_value,
    oi.price + oi.freight_value AS total_amount,
    DATEDIFF('day', o.order_purchase_timestamp, o.order_delivered_customer_date) AS delivery_days,
    DATEDIFF('day', o.order_purchase_timestamp, o.order_estimated_delivery_date) AS estimated_delivery_days,
    IFF(o.order_delivered_customer_date > o.order_estimated_delivery_date, 1, 0) AS is_delayed
FROM RAW.OLIST_ORDER_ITEMS oi
JOIN RAW.OLIST_ORDERS o ON oi.order_id = o.order_id
LEFT JOIN ANALYTICS.DIM_CUSTOMER c ON o.customer_id = c.customer_id
LEFT JOIN ANALYTICS.DIM_PRODUCT p ON oi.product_id = p.product_id
LEFT JOIN ANALYTICS.DIM_SELLER s ON oi.seller_id = s.seller_id
LEFT JOIN ANALYTICS.DIM_ORDER_STATUS os ON o.order_status = os.order_status
LEFT JOIN ANALYTICS.DIM_DATE d ON DATE(o.order_purchase_timestamp) = d.full_date;

CREATE OR REPLACE TABLE ANALYTICS.FACT_PAYMENTS AS
SELECT
    ROW_NUMBER() OVER (ORDER BY pay.order_id, pay.payment_sequential) AS payment_key,
    pay.order_id,
    pay.payment_sequential,
    c.customer_key,
    d.date_key,
    os.order_status_key,
    pay.payment_type,
    pay.payment_installments,
    pay.payment_value
FROM RAW.OLIST_ORDER_PAYMENTS pay
JOIN RAW.OLIST_ORDERS o ON pay.order_id = o.order_id
LEFT JOIN ANALYTICS.DIM_CUSTOMER c ON o.customer_id = c.customer_id
LEFT JOIN ANALYTICS.DIM_ORDER_STATUS os ON o.order_status = os.order_status
LEFT JOIN ANALYTICS.DIM_DATE d ON DATE(o.order_purchase_timestamp) = d.full_date;
