"""Airflow DAG for Olist retail ETL pipeline."""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = "/opt/airflow/project"
PYTHON_CMD = f"cd {PROJECT_ROOT} && PYTHONPATH={PROJECT_ROOT}/src python"

with DAG(
    dag_id="olist_retail_etl_pipeline",
    description="Validate, transform, quality-check, and load Olist retail data into MySQL.",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    default_args={
        "owner": "garvit",
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },
    tags=["retail", "olist", "etl", "mysql", "data-engineering"],
) as dag:

    validate_raw_files = BashOperator(
        task_id="validate_raw_files",
        bash_command=f"{PYTHON_CMD} src/validate_raw_data.py",
    )

    transform_to_star_schema = BashOperator(
        task_id="transform_to_star_schema",
        bash_command=f"{PYTHON_CMD} src/transform_olist_data.py",
    )

    run_quality_checks = BashOperator(
        task_id="run_data_quality_checks",
        bash_command=f"{PYTHON_CMD} src/data_quality.py",
    )

    load_to_mysql = BashOperator(
        task_id="load_to_mysql_warehouse",
        bash_command=f"{PYTHON_CMD} src/load_mysql.py",
    )

    validate_raw_files >> transform_to_star_schema >> run_quality_checks >> load_to_mysql
