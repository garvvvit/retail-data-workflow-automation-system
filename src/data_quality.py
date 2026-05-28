"""Data quality checks for processed Olist warehouse tables."""

from pathlib import Path
import pandas as pd

from config import PROCESSED_DATA_DIR

PROCESSED_FILES = {
    "dim_customer": "dim_customer.csv",
    "dim_product": "dim_product.csv",
    "dim_seller": "dim_seller.csv",
    "dim_date": "dim_date.csv",
    "dim_order_status": "dim_order_status.csv",
    "fact_order_items": "fact_order_items.csv",
    "fact_payments": "fact_payments.csv",
}


def _read_processed(name: str, processed_dir: Path = PROCESSED_DATA_DIR) -> pd.DataFrame:
    file_path = processed_dir / PROCESSED_FILES[name]
    if not file_path.exists():
        raise FileNotFoundError(f"Missing processed file: {file_path}")
    return pd.read_csv(file_path)


def assert_not_empty(df: pd.DataFrame, table_name: str) -> None:
    if df.empty:
        raise ValueError(f"Data quality failed: {table_name} is empty.")


def assert_unique_key(df: pd.DataFrame, table_name: str, key_column: str) -> None:
    if df[key_column].duplicated().any():
        duplicates = df[df[key_column].duplicated()][key_column].head().tolist()
        raise ValueError(f"Data quality failed: {table_name}.{key_column} has duplicates. Sample: {duplicates}")


def assert_no_nulls(df: pd.DataFrame, table_name: str, columns: list[str]) -> None:
    for column in columns:
        if df[column].isna().any():
            raise ValueError(f"Data quality failed: {table_name}.{column} contains null values.")


def assert_non_negative(df: pd.DataFrame, table_name: str, columns: list[str]) -> None:
    for column in columns:
        if (df[column] < 0).any():
            raise ValueError(f"Data quality failed: {table_name}.{column} contains negative values.")


def assert_foreign_keys(fact: pd.DataFrame, dim: pd.DataFrame, fact_col: str, dim_col: str, fact_name: str, dim_name: str) -> None:
    fact_values = set(fact[fact_col].dropna().astype(int))
    dim_values = set(dim[dim_col].dropna().astype(int))
    missing = fact_values - dim_values
    if missing:
        sample = list(missing)[:5]
        raise ValueError(f"Data quality failed: {fact_name}.{fact_col} has keys not present in {dim_name}.{dim_col}. Sample: {sample}")


def run_data_quality_checks() -> None:
    dim_customer = _read_processed("dim_customer")
    dim_product = _read_processed("dim_product")
    dim_seller = _read_processed("dim_seller")
    dim_date = _read_processed("dim_date")
    dim_order_status = _read_processed("dim_order_status")
    fact_order_items = _read_processed("fact_order_items")
    fact_payments = _read_processed("fact_payments")

    tables = {
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_seller": dim_seller,
        "dim_date": dim_date,
        "dim_order_status": dim_order_status,
        "fact_order_items": fact_order_items,
        "fact_payments": fact_payments,
    }

    for table_name, dataframe in tables.items():
        assert_not_empty(dataframe, table_name)

    assert_unique_key(dim_customer, "dim_customer", "customer_key")
    assert_unique_key(dim_product, "dim_product", "product_key")
    assert_unique_key(dim_seller, "dim_seller", "seller_key")
    assert_unique_key(dim_date, "dim_date", "date_key")
    assert_unique_key(dim_order_status, "dim_order_status", "order_status_key")
    assert_unique_key(fact_order_items, "fact_order_items", "order_item_key")
    assert_unique_key(fact_payments, "fact_payments", "payment_key")

    assert_no_nulls(fact_order_items, "fact_order_items", ["order_id", "customer_key", "product_key", "seller_key", "date_key"])
    assert_no_nulls(fact_payments, "fact_payments", ["order_id", "customer_key", "date_key", "payment_type"])

    assert_non_negative(fact_order_items, "fact_order_items", ["price", "freight_value", "total_amount"])
    assert_non_negative(fact_payments, "fact_payments", ["payment_installments", "payment_value"])

    assert_foreign_keys(fact_order_items, dim_customer, "customer_key", "customer_key", "fact_order_items", "dim_customer")
    assert_foreign_keys(fact_order_items, dim_product, "product_key", "product_key", "fact_order_items", "dim_product")
    assert_foreign_keys(fact_order_items, dim_seller, "seller_key", "seller_key", "fact_order_items", "dim_seller")
    assert_foreign_keys(fact_order_items, dim_date, "date_key", "date_key", "fact_order_items", "dim_date")
    assert_foreign_keys(fact_order_items, dim_order_status, "order_status_key", "order_status_key", "fact_order_items", "dim_order_status")
    assert_foreign_keys(fact_payments, dim_customer, "customer_key", "customer_key", "fact_payments", "dim_customer")
    assert_foreign_keys(fact_payments, dim_date, "date_key", "date_key", "fact_payments", "dim_date")
    assert_foreign_keys(fact_payments, dim_order_status, "order_status_key", "order_status_key", "fact_payments", "dim_order_status")

    print("All data quality checks passed.")


if __name__ == "__main__":
    run_data_quality_checks()
