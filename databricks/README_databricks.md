# Databricks Optional Version

Use this version if you want to show Databricks/PySpark knowledge.

## Architecture

```text
Raw CSV files
   ↓
Bronze Layer
   ↓
Silver Layer
   ↓
Gold Layer / Star Schema
   ↓
SQL Analytics
```

## How to Use

1. Create Databricks Free Edition or trial workspace.
2. Upload Olist CSV files to `/FileStore/olist/raw/`.
3. Import `notebooks/olist_bronze_silver_gold.py` as a Databricks notebook.
4. Run cells step by step.

## Interview Explanation

I added a Databricks version to demonstrate lakehouse-style processing using PySpark. The raw CSV files are treated as the Bronze layer, cleaned data becomes the Silver layer, and star-schema analytics tables represent the Gold layer.
