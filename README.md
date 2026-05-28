# Retail Data Workflow Automation System

End-to-end data engineering project using the **Brazilian E-Commerce Public Dataset by Olist** from Kaggle.

This project takes raw e-commerce CSV files, validates them, transforms them into a star-schema data model, runs data quality checks, and loads analytics-ready tables into MySQL. Apache Airflow orchestrates the pipeline, and Docker Compose runs the local environment.

## Tech Stack

- Python
- Pandas
- Apache Airflow
- MySQL
- Docker Compose
- SQL
- Optional: Databricks / PySpark
- Optional: Snowflake

## Dataset

Dataset: Brazilian E-Commerce Public Dataset by Olist  
Source: Kaggle

Download the dataset from Kaggle and place these CSV files inside `data/raw/`:

```text
olist_orders_dataset.csv
olist_customers_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
product_category_name_translation.csv
```

Optional files not used in Version 1:

```text
olist_order_reviews_dataset.csv
olist_geolocation_dataset.csv
```

## Business Objective

Build a retail/e-commerce analytics data pipeline that can answer questions such as:

- What is the monthly revenue trend?
- Which product categories generate the highest revenue?
- Which states have the highest order volume?
- Which sellers generate the most sales?
- Which payment methods are most used?
- What is the average delivery time?

## Architecture

```text
Kaggle Olist CSV Files
        ↓
Raw Data Validation
        ↓
Python/Pandas Transformation
        ↓
Star Schema Tables
        ↓
Data Quality Checks
        ↓
MySQL Data Warehouse
        ↓
Analytical SQL Queries
        ↓
Airflow Orchestration + Docker Environment
```

## Data Model

The raw Olist files are transformed into fact and dimension tables.

```text
                 dim_customer
                      |
dim_product ---- fact_order_items ---- dim_seller
                      |
                   dim_date
                      |
              dim_order_status

fact_payments connects to dim_customer, dim_date, and dim_order_status.
```

### Dimension Tables

- `dim_customer`
- `dim_product`
- `dim_seller`
- `dim_date`
- `dim_order_status`

### Fact Tables

- `fact_order_items`
- `fact_payments`

## Folder Structure

```text
retail-data-workflow-automation-system/
│
├── airflow/dags/                  # Airflow DAG files
├── data/raw/                      # Kaggle raw CSV files
├── data/processed/                # Transformed fact/dimension CSV files
├── docs/                          # Project explanation and interview notes
├── sql/                           # MySQL schema and analytics queries
├── snowflake/                     # Optional Snowflake version
├── databricks/notebooks/          # Optional Databricks PySpark version
├── src/                           # Python ETL source code
├── tests/                         # Unit tests
├── docker-compose.yml             # Airflow + MySQL local setup
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variable sample
└── README.md
```

## Run Locally Without Airflow

Use this first as a learner. It helps you understand the pipeline step by step.

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Place Kaggle CSV files inside:

```text
data/raw/
```

Run pipeline scripts:

```powershell
python src/validate_raw_data.py
python src/transform_olist_data.py
python src/data_quality.py
```

This creates processed files in:

```text
data/processed/
```

## Run Full Project with Docker + Airflow + MySQL

Make sure Docker Desktop is running.

```powershell
copy .env.example .env
docker compose up airflow-init
docker compose up -d
```

Open Airflow:

```text
http://localhost:8080
```

Login:

```text
username: airflow
password: airflow
```

Trigger DAG:

```text
olist_retail_etl_pipeline
```

## Check MySQL Tables

```powershell
docker exec -it retail-mysql mysql -uretail_user -pretail_pass retail_dw
```

Then run:

```sql
SHOW TABLES;
SELECT COUNT(*) FROM fact_order_items;
SELECT COUNT(*) FROM fact_payments;
SELECT * FROM etl_audit ORDER BY run_timestamp DESC;
```

## Run Analytical Queries

Use queries from:

```text
sql/analytical_queries.sql
```

Example:

```sql
SELECT
    d.year,
    d.month,
    ROUND(SUM(f.total_amount), 2) AS monthly_revenue
FROM fact_order_items f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
```

## Optional Snowflake Version

Snowflake files are available inside:

```text
snowflake/
```

This version is useful if you want to show cloud data warehouse knowledge.

## Optional Databricks Version

Databricks notebook script is available inside:

```text
databricks/notebooks/olist_bronze_silver_gold.py
```

This version follows Bronze, Silver, Gold lakehouse layers using PySpark/Delta.

## Resume Bullets

- Built an end-to-end retail ETL pipeline using Python, Pandas, Apache Airflow, MySQL, and Docker to process Brazilian e-commerce order data.
- Designed a star schema with fact_order_items, fact_payments, dim_customer, dim_product, dim_seller, dim_date, and dim_order_status tables for analytics reporting.
- Implemented raw file validation and data quality checks to detect missing files, duplicate keys, null values, and invalid transaction amounts before warehouse loading.
- Automated ETL workflow using Airflow DAGs with task dependencies for validation, transformation, quality checks, and MySQL loading.
- Developed SQL analytical queries for monthly revenue, top product categories, payment trends, seller performance, and regional sales insights.

## 60-Second Interview Explanation

I built a retail data workflow automation system using the Brazilian E-Commerce dataset by Olist from Kaggle. The dataset contains real e-commerce order data such as customers, orders, products, sellers, payments, and order items. I designed an ETL pipeline where raw CSV files are validated, transformed using Python and Pandas, converted into star-schema fact and dimension tables, and loaded into MySQL. Apache Airflow orchestrates the process with separate tasks for validation, transformation, data quality checks, and loading. Docker Compose is used to run Airflow and MySQL locally. The final warehouse supports analytics queries such as monthly revenue, top-selling categories, seller performance, payment trends, and regional sales.
