USE DATABASE OLIST_RETAIL_DW;
USE SCHEMA RAW;
USE WAREHOUSE OLIST_WH;

CREATE OR REPLACE TABLE OLIST_ORDERS (
    order_id STRING,
    customer_id STRING,
    order_status STRING,
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
);

CREATE OR REPLACE TABLE OLIST_CUSTOMERS (
    customer_id STRING,
    customer_unique_id STRING,
    customer_zip_code_prefix NUMBER,
    customer_city STRING,
    customer_state STRING
);

CREATE OR REPLACE TABLE OLIST_ORDER_ITEMS (
    order_id STRING,
    order_item_id NUMBER,
    product_id STRING,
    seller_id STRING,
    shipping_limit_date TIMESTAMP,
    price FLOAT,
    freight_value FLOAT
);

CREATE OR REPLACE TABLE OLIST_ORDER_PAYMENTS (
    order_id STRING,
    payment_sequential NUMBER,
    payment_type STRING,
    payment_installments NUMBER,
    payment_value FLOAT
);

CREATE OR REPLACE TABLE OLIST_PRODUCTS (
    product_id STRING,
    product_category_name STRING,
    product_name_lenght FLOAT,
    product_description_lenght FLOAT,
    product_photos_qty FLOAT,
    product_weight_g FLOAT,
    product_length_cm FLOAT,
    product_height_cm FLOAT,
    product_width_cm FLOAT
);

CREATE OR REPLACE TABLE OLIST_SELLERS (
    seller_id STRING,
    seller_zip_code_prefix NUMBER,
    seller_city STRING,
    seller_state STRING
);

CREATE OR REPLACE TABLE PRODUCT_CATEGORY_TRANSLATION (
    product_category_name STRING,
    product_category_name_english STRING
);

-- Upload files into @RAW.OLIST_STAGE using Snowsight UI first.
-- Then run COPY commands. Adjust file names if Snowflake shows compressed file names.

COPY INTO OLIST_ORDERS FROM @OLIST_STAGE/olist_orders_dataset.csv FILE_FORMAT = RAW.CSV_FORMAT;
COPY INTO OLIST_CUSTOMERS FROM @OLIST_STAGE/olist_customers_dataset.csv FILE_FORMAT = RAW.CSV_FORMAT;
COPY INTO OLIST_ORDER_ITEMS FROM @OLIST_STAGE/olist_order_items_dataset.csv FILE_FORMAT = RAW.CSV_FORMAT;
COPY INTO OLIST_ORDER_PAYMENTS FROM @OLIST_STAGE/olist_order_payments_dataset.csv FILE_FORMAT = RAW.CSV_FORMAT;
COPY INTO OLIST_PRODUCTS FROM @OLIST_STAGE/olist_products_dataset.csv FILE_FORMAT = RAW.CSV_FORMAT;
COPY INTO OLIST_SELLERS FROM @OLIST_STAGE/olist_sellers_dataset.csv FILE_FORMAT = RAW.CSV_FORMAT;
COPY INTO PRODUCT_CATEGORY_TRANSLATION FROM @OLIST_STAGE/product_category_name_translation.csv FILE_FORMAT = RAW.CSV_FORMAT;
