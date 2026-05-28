"""Load processed star schema CSV files into MySQL."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

from config import MYSQL_CONFIG, PROCESSED_DATA_DIR, SQL_DIR
from data_quality import run_data_quality_checks

TABLE_LOAD_ORDER = [
    "dim_customer",
    "dim_product",
    "dim_seller",
    "dim_date",
    "dim_order_status",
    "fact_order_items",
    "fact_payments",
]


def get_mysql_engine():
    cfg = MYSQL_CONFIG
    url = (
        f"mysql+pymysql://{cfg['user']}:{cfg['password']}"
        f"@{cfg['host']}:{cfg['port']}/{cfg['database']}?charset=utf8mb4"
    )
    return create_engine(url, pool_pre_ping=True)


def execute_schema(engine) -> None:
    schema_path = SQL_DIR / "mysql_schema.sql"
    schema_sql = schema_path.read_text(encoding="utf-8")
    statements = [stmt.strip() for stmt in schema_sql.split(";") if stmt.strip()]

    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))


def load_processed_tables_to_mysql() -> None:
    run_data_quality_checks()
    engine = get_mysql_engine()
    execute_schema(engine)

    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in ["fact_payments", "fact_order_items", "dim_order_status", "dim_date", "dim_seller", "dim_product", "dim_customer"]:
            conn.execute(text(f"TRUNCATE TABLE {table}"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

    for table_name in TABLE_LOAD_ORDER:
        csv_path = PROCESSED_DATA_DIR / f"{table_name}.csv"
        df = pd.read_csv(csv_path)
        df.to_sql(table_name, con=engine, if_exists="append", index=False, chunksize=5000)
        print(f"Loaded {table_name}: {len(df):,} rows")

    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO etl_audit (pipeline_name, run_timestamp, status, records_loaded)
                VALUES (:pipeline_name, :run_timestamp, :status, :records_loaded)
                """
            ),
            {
                "pipeline_name": "olist_retail_etl_pipeline",
                "run_timestamp": datetime.now(timezone.utc).replace(tzinfo=None),
                "status": "SUCCESS",
                "records_loaded": int(pd.read_csv(PROCESSED_DATA_DIR / "fact_order_items.csv").shape[0]),
            },
        )

    print("MySQL warehouse load completed successfully.")


if __name__ == "__main__":
    load_processed_tables_to_mysql()
