CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INT PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix INT,
    customer_city VARCHAR(100),
    customer_state VARCHAR(10),
    INDEX idx_dim_customer_id (customer_id),
    INDEX idx_dim_customer_state (customer_state)
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_key INT PRIMARY KEY,
    product_id VARCHAR(50) NOT NULL,
    product_category_name VARCHAR(150),
    product_category_name_english VARCHAR(150),
    product_name_lenght DOUBLE,
    product_description_lenght DOUBLE,
    product_photos_qty DOUBLE,
    product_weight_g DOUBLE,
    product_length_cm DOUBLE,
    product_height_cm DOUBLE,
    product_width_cm DOUBLE,
    INDEX idx_dim_product_id (product_id),
    INDEX idx_dim_product_category (product_category_name_english)
);

CREATE TABLE IF NOT EXISTS dim_seller (
    seller_key INT PRIMARY KEY,
    seller_id VARCHAR(50) NOT NULL,
    seller_zip_code_prefix INT,
    seller_city VARCHAR(100),
    seller_state VARCHAR(10),
    INDEX idx_dim_seller_id (seller_id),
    INDEX idx_dim_seller_state (seller_state)
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL,
    day INT,
    month INT,
    month_name VARCHAR(20),
    quarter INT,
    year INT,
    day_of_week VARCHAR(20),
    INDEX idx_dim_date_year_month (year, month)
);

CREATE TABLE IF NOT EXISTS dim_order_status (
    order_status_key INT PRIMARY KEY,
    order_status VARCHAR(50) NOT NULL,
    INDEX idx_dim_order_status (order_status)
);

CREATE TABLE IF NOT EXISTS fact_order_items (
    order_item_key INT PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    order_item_id INT,
    customer_key INT,
    product_key INT,
    seller_key INT,
    date_key INT,
    order_status_key INT,
    price DECIMAL(12,2),
    freight_value DECIMAL(12,2),
    total_amount DECIMAL(12,2),
    delivery_days INT NULL,
    estimated_delivery_days INT NULL,
    is_delayed TINYINT,
    INDEX idx_fact_order_items_order_id (order_id),
    INDEX idx_fact_order_items_date_key (date_key),
    INDEX idx_fact_order_items_product_key (product_key),
    CONSTRAINT fk_foi_customer FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    CONSTRAINT fk_foi_product FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
    CONSTRAINT fk_foi_seller FOREIGN KEY (seller_key) REFERENCES dim_seller(seller_key),
    CONSTRAINT fk_foi_date FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CONSTRAINT fk_foi_status FOREIGN KEY (order_status_key) REFERENCES dim_order_status(order_status_key)
);

CREATE TABLE IF NOT EXISTS fact_payments (
    payment_key INT PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    payment_sequential INT,
    customer_key INT,
    date_key INT,
    order_status_key INT,
    payment_type VARCHAR(50),
    payment_installments INT,
    payment_value DECIMAL(12,2),
    INDEX idx_fact_payments_order_id (order_id),
    INDEX idx_fact_payments_payment_type (payment_type),
    CONSTRAINT fk_fp_customer FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    CONSTRAINT fk_fp_date FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CONSTRAINT fk_fp_status FOREIGN KEY (order_status_key) REFERENCES dim_order_status(order_status_key)
);

CREATE TABLE IF NOT EXISTS etl_audit (
    audit_id INT AUTO_INCREMENT PRIMARY KEY,
    pipeline_name VARCHAR(100),
    run_timestamp DATETIME,
    status VARCHAR(20),
    records_loaded INT
);
