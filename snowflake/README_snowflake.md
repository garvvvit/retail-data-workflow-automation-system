# Snowflake Optional Version

This folder contains a Snowflake version of the project.

Use Snowflake if you want to show cloud data warehouse skills.

## Suggested Flow

```text
Local Kaggle CSV files
        ↓
Snowflake Stage
        ↓
Raw Tables
        ↓
Star Schema Tables
        ↓
Analytics Queries
```

## Steps

1. Create a Snowflake free trial account.
2. Create database, schema, warehouse, file format, and stage using `01_create_objects.sql`.
3. Upload CSV files into the internal stage using Snowsight UI.
4. Load raw tables using `02_load_raw_tables.sql`.
5. Create star schema tables using `03_transform_star_schema.sql`.
6. Run analytics from `04_analytics_queries.sql`.

## Interview Explanation

I created a Snowflake version to show how the same raw e-commerce dataset can be loaded into a cloud data warehouse. The pipeline uses stages for file loading, raw tables for landing data, and SQL transformations to create star-schema analytics tables.
