# Runbook

## Step 1: Download Dataset

Download the Olist Brazilian E-Commerce dataset from Kaggle and place required CSV files in `data/raw`.

## Step 2: Run Locally

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python src/validate_raw_data.py
python src/transform_olist_data.py
python src/data_quality.py
```

## Step 3: Run with Docker and Airflow

```powershell
docker compose up airflow-init
docker compose up -d
```

Open Airflow at:

```text
http://localhost:8080
```

Trigger DAG:

```text
olist_retail_etl_pipeline
```

## Step 4: Verify MySQL

```powershell
docker exec -it retail-mysql mysql -uretail_user -pretail_pass retail_dw
```

```sql
SHOW TABLES;
SELECT COUNT(*) FROM fact_order_items;
SELECT COUNT(*) FROM fact_payments;
SELECT * FROM etl_audit ORDER BY run_timestamp DESC;
```

## Common Issues

### Airflow UI not opening

Wait 1-2 minutes after `docker compose up -d`, then refresh.

### Port 8080 already in use

Change `8080:8080` to `8082:8080` in `docker-compose.yml` and open `http://localhost:8082`.

### MySQL port 3307 already in use

Change `3307:3306` to `3308:3306` in `docker-compose.yml`.

### Missing CSV file error

Make sure all required Olist files are inside `data/raw` with exact names.
