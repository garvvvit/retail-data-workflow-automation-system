# Interview Questions and Answers

## 1. Explain your project.

I built a retail data workflow automation system using the Olist Brazilian E-Commerce dataset from Kaggle. The pipeline validates raw CSV files, transforms them using Python and Pandas, creates star-schema fact and dimension tables, runs data quality checks, and loads the final tables into MySQL. Apache Airflow orchestrates the workflow and Docker Compose runs the local environment.

## 2. Why did you choose the Olist dataset?

I chose it because it is a real-world e-commerce dataset with multiple related tables such as orders, customers, products, sellers, payments, and order items. It is suitable for demonstrating ETL, joins, data cleaning, star schema modeling, and business analytics.

## 3. What are your fact tables?

The main fact tables are `fact_order_items` and `fact_payments`. `fact_order_items` stores item-level sales transactions, while `fact_payments` stores payment-level information.

## 4. What are your dimension tables?

The dimension tables are `dim_customer`, `dim_product`, `dim_seller`, `dim_date`, and `dim_order_status`.

## 5. Why did you create dim_date?

`dim_date` makes time-based reporting easier. Instead of extracting year or month repeatedly from timestamps, we store reusable calendar attributes such as year, month, quarter, and day of week.

## 6. Why did you use Airflow?

Airflow is used to orchestrate the pipeline. It controls task order, scheduling, retries, and monitoring. In this project, Airflow runs validation, transformation, quality checks, and MySQL loading in sequence.

## 7. Why did you use Docker?

Docker makes the project environment reproducible. Instead of installing Airflow and MySQL manually, Docker Compose starts all required services locally.

## 8. What data quality checks did you implement?

I checked that output tables are not empty, primary keys are unique, important columns are not null, amount columns are non-negative, and fact table foreign keys exist in dimension tables.

## 9. Why are dimensions loaded before facts?

Fact tables contain foreign keys that reference dimension tables. If dimensions are not loaded first, fact table loading can fail due to foreign key constraints.

## 10. Did you use Spark?

The main version uses Pandas because the dataset size is manageable. I also added an optional Databricks/PySpark version to show how the same logic can scale using a lakehouse-style Bronze, Silver, Gold architecture.
