"""Central project configuration."""

from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(os.getenv("PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()
RAW_DATA_DIR = Path(os.getenv("RAW_DATA_DIR", PROJECT_ROOT / "data" / "raw")).resolve()
PROCESSED_DATA_DIR = Path(os.getenv("PROCESSED_DATA_DIR", PROJECT_ROOT / "data" / "processed")).resolve()
SQL_DIR = Path(os.getenv("SQL_DIR", PROJECT_ROOT / "sql")).resolve()
REPORTS_DIR = Path(os.getenv("REPORTS_DIR", PROJECT_ROOT / "data" / "reports")).resolve()

REQUIRED_RAW_FILES = [
    "olist_orders_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3307")),
    "database": os.getenv("MYSQL_DATABASE", "retail_dw"),
    "user": os.getenv("MYSQL_USER", "retail_user"),
    "password": os.getenv("MYSQL_PASSWORD", "retail_pass"),
}


def ensure_directories() -> None:
    """Create required local folders if they do not exist."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
