# Project Overview

## Project Title

Retail Data Workflow Automation System

## Dataset

Brazilian E-Commerce Public Dataset by Olist from Kaggle.

## Problem Statement

E-commerce companies collect order, customer, product, seller, and payment data from multiple systems. This raw data is not directly suitable for reporting because it is spread across multiple files and requires cleaning, joining, validation, and modeling.

This project solves that problem by building an automated ETL pipeline that converts raw Olist CSV files into a clean star-schema warehouse for analytics.

## End-to-End Flow

1. Raw CSV files are placed in `data/raw`.
2. Pipeline validates that all required files are present.
3. Python/Pandas reads and transforms raw files.
4. Dimension and fact tables are created.
5. Data quality checks validate output tables.
6. Processed tables are loaded into MySQL.
7. SQL queries are used for business reporting.
8. Airflow orchestrates the workflow.
9. Docker Compose runs Airflow and MySQL locally.

## Why This Is a Data Engineering Project

This is a data engineering project because it includes:

- Data ingestion from raw CSV sources
- Data validation
- Data cleaning and transformation
- Star schema modeling
- Data quality checks
- Warehouse loading
- SQL analytics
- Workflow orchestration
- Dockerized local deployment
- Documentation and interview-ready explanation
