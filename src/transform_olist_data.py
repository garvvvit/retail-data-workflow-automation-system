"""Transform Olist raw CSV files into analytics-ready star schema tables."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR, ensure_directories
from validate_raw_data import validate_required_files


def _read_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(RAW_DATA_DIR / filename)


def _create_date_dimension(orders: pd.DataFrame) -> pd.DataFrame:
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    all_dates = []
    for column in date_columns:
        if column in orders.columns:
            values = pd.to_datetime(orders[column], errors="coerce").dropna().dt.date
            all_dates.extend(values.tolist())

    unique_dates = sorted(set(all_dates))
    dim_date = pd.DataFrame({"full_date": pd.to_datetime(unique_dates)})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["day"] = dim_date["full_date"].dt.day
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["day_of_week"] = dim_date["full_date"].dt.day_name()
    return dim_date[["date_key", "full_date", "day", "month", "month_name", "quarter", "year", "day_of_week"]]


def transform_olist_data() -> None:
    ensure_directories()
    validate_required_files()

    orders = _read_csv("olist_orders_dataset.csv")
    customers = _read_csv("olist_customers_dataset.csv")
    order_items = _read_csv("olist_order_items_dataset.csv")
    payments = _read_csv("olist_order_payments_dataset.csv")
    products = _read_csv("olist_products_dataset.csv")
    sellers = _read_csv("olist_sellers_dataset.csv")
    category_translation = _read_csv("product_category_name_translation.csv")

    # Convert important date columns.
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        if col in orders.columns:
            orders[col] = pd.to_datetime(orders[col], errors="coerce")

    # Dimension: customer
    dim_customer = customers[[
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ]].drop_duplicates().copy()
    dim_customer = dim_customer.sort_values("customer_id").reset_index(drop=True)
    dim_customer.insert(0, "customer_key", range(1, len(dim_customer) + 1))
    dim_customer["customer_city"] = dim_customer["customer_city"].fillna("unknown").str.lower().str.strip()
    dim_customer["customer_state"] = dim_customer["customer_state"].fillna("unknown").str.upper().str.strip()

    # Dimension: product
    products_enriched = products.merge(category_translation, on="product_category_name", how="left")
    dim_product = products_enriched[[
        "product_id",
        "product_category_name",
        "product_category_name_english",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ]].drop_duplicates().copy()
    dim_product = dim_product.sort_values("product_id").reset_index(drop=True)
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))
    dim_product["product_category_name"] = dim_product["product_category_name"].fillna("unknown")
    dim_product["product_category_name_english"] = dim_product["product_category_name_english"].fillna(dim_product["product_category_name"])
    numeric_product_cols = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ]
    for col in numeric_product_cols:
        dim_product[col] = pd.to_numeric(dim_product[col], errors="coerce").fillna(0)

    # Dimension: seller
    dim_seller = sellers[[
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    ]].drop_duplicates().copy()
    dim_seller = dim_seller.sort_values("seller_id").reset_index(drop=True)
    dim_seller.insert(0, "seller_key", range(1, len(dim_seller) + 1))
    dim_seller["seller_city"] = dim_seller["seller_city"].fillna("unknown").str.lower().str.strip()
    dim_seller["seller_state"] = dim_seller["seller_state"].fillna("unknown").str.upper().str.strip()

    # Dimension: date and order status
    dim_date = _create_date_dimension(orders)
    dim_order_status = pd.DataFrame({"order_status": sorted(orders["order_status"].dropna().unique())})
    dim_order_status.insert(0, "order_status_key", range(1, len(dim_order_status) + 1))

    # Fact: order items
    fact_order_items = order_items.merge(
        orders[[
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ]],
        on="order_id",
        how="left",
    )
    fact_order_items = fact_order_items.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id", how="left")
    fact_order_items = fact_order_items.merge(dim_product[["product_key", "product_id"]], on="product_id", how="left")
    fact_order_items = fact_order_items.merge(dim_seller[["seller_key", "seller_id"]], on="seller_id", how="left")
    fact_order_items = fact_order_items.merge(dim_order_status, on="order_status", how="left")
    fact_order_items["purchase_date"] = pd.to_datetime(fact_order_items["order_purchase_timestamp"], errors="coerce").dt.normalize()
    fact_order_items["date_key"] = fact_order_items["purchase_date"].dt.strftime("%Y%m%d").astype("Int64")
    fact_order_items["price"] = pd.to_numeric(fact_order_items["price"], errors="coerce").fillna(0)
    fact_order_items["freight_value"] = pd.to_numeric(fact_order_items["freight_value"], errors="coerce").fillna(0)
    fact_order_items["total_amount"] = fact_order_items["price"] + fact_order_items["freight_value"]
    fact_order_items["delivery_days"] = (
        pd.to_datetime(fact_order_items["order_delivered_customer_date"], errors="coerce")
        - pd.to_datetime(fact_order_items["order_purchase_timestamp"], errors="coerce")
    ).dt.days
    fact_order_items["estimated_delivery_days"] = (
        pd.to_datetime(fact_order_items["order_estimated_delivery_date"], errors="coerce")
        - pd.to_datetime(fact_order_items["order_purchase_timestamp"], errors="coerce")
    ).dt.days
    fact_order_items["is_delayed"] = (
        pd.to_datetime(fact_order_items["order_delivered_customer_date"], errors="coerce")
        > pd.to_datetime(fact_order_items["order_estimated_delivery_date"], errors="coerce")
    ).fillna(False).astype(int)
    fact_order_items = fact_order_items.sort_values(["order_id", "order_item_id"]).reset_index(drop=True)
    fact_order_items.insert(0, "order_item_key", range(1, len(fact_order_items) + 1))
    fact_order_items = fact_order_items[[
        "order_item_key",
        "order_id",
        "order_item_id",
        "customer_key",
        "product_key",
        "seller_key",
        "date_key",
        "order_status_key",
        "price",
        "freight_value",
        "total_amount",
        "delivery_days",
        "estimated_delivery_days",
        "is_delayed",
    ]]

    # Fact: payments
    fact_payments = payments.merge(
        orders[["order_id", "customer_id", "order_status", "order_purchase_timestamp"]],
        on="order_id",
        how="left",
    )
    fact_payments = fact_payments.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id", how="left")
    fact_payments = fact_payments.merge(dim_order_status, on="order_status", how="left")
    fact_payments["purchase_date"] = pd.to_datetime(fact_payments["order_purchase_timestamp"], errors="coerce").dt.normalize()
    fact_payments["date_key"] = fact_payments["purchase_date"].dt.strftime("%Y%m%d").astype("Int64")
    fact_payments["payment_value"] = pd.to_numeric(fact_payments["payment_value"], errors="coerce").fillna(0)
    fact_payments["payment_installments"] = pd.to_numeric(fact_payments["payment_installments"], errors="coerce").fillna(0).astype(int)
    fact_payments = fact_payments.sort_values(["order_id", "payment_sequential"]).reset_index(drop=True)
    fact_payments.insert(0, "payment_key", range(1, len(fact_payments) + 1))
    fact_payments = fact_payments[[
        "payment_key",
        "order_id",
        "payment_sequential",
        "customer_key",
        "date_key",
        "order_status_key",
        "payment_type",
        "payment_installments",
        "payment_value",
    ]]

    outputs = {
        "dim_customer.csv": dim_customer,
        "dim_product.csv": dim_product,
        "dim_seller.csv": dim_seller,
        "dim_date.csv": dim_date,
        "dim_order_status.csv": dim_order_status,
        "fact_order_items.csv": fact_order_items,
        "fact_payments.csv": fact_payments,
    }

    for filename, dataframe in outputs.items():
        dataframe.to_csv(PROCESSED_DATA_DIR / filename, index=False)
        print(f"Saved {filename}: {len(dataframe):,} rows")

    print("Transformation completed successfully.")


if __name__ == "__main__":
    transform_olist_data()
