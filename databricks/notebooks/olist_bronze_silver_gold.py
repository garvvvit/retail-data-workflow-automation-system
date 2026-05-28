# Databricks notebook source
# MAGIC %md
# MAGIC # Olist Retail Data Pipeline - Bronze, Silver, Gold
# MAGIC
# MAGIC This optional notebook shows how the same project can be built in Databricks using PySpark and Delta tables.
# MAGIC
# MAGIC Upload Olist CSV files into a folder like:
# MAGIC
# MAGIC `/FileStore/olist/raw/`

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

raw_path = "/FileStore/olist/raw"
bronze_path = "/tmp/olist/bronze"
silver_path = "/tmp/olist/silver"
gold_path = "/tmp/olist/gold"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bronze Layer: Raw CSV Ingestion

# COMMAND ----------

orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/olist_orders_dataset.csv")
customers = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/olist_customers_dataset.csv")
order_items = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/olist_order_items_dataset.csv")
payments = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/olist_order_payments_dataset.csv")
products = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/olist_products_dataset.csv")
sellers = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/olist_sellers_dataset.csv")
category_translation = spark.read.option("header", True).option("inferSchema", True).csv(f"{raw_path}/product_category_name_translation.csv")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Silver Layer: Cleaning and Standardization

# COMMAND ----------

orders_silver = (
    orders
    .withColumn("order_purchase_timestamp", F.to_timestamp("order_purchase_timestamp"))
    .withColumn("order_delivered_customer_date", F.to_timestamp("order_delivered_customer_date"))
    .withColumn("order_estimated_delivery_date", F.to_timestamp("order_estimated_delivery_date"))
)

customers_silver = (
    customers
    .withColumn("customer_city", F.lower(F.trim("customer_city")))
    .withColumn("customer_state", F.upper(F.trim("customer_state")))
)

sellers_silver = (
    sellers
    .withColumn("seller_city", F.lower(F.trim("seller_city")))
    .withColumn("seller_state", F.upper(F.trim("seller_state")))
)

products_silver = (
    products
    .join(category_translation, on="product_category_name", how="left")
    .fillna({"product_category_name": "unknown", "product_category_name_english": "unknown"})
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gold Layer: Star Schema

# COMMAND ----------

window_customer = Window.orderBy("customer_id")
dim_customer = customers_silver.select(
    "customer_id",
    "customer_unique_id",
    "customer_zip_code_prefix",
    "customer_city",
    "customer_state"
).dropDuplicates().withColumn("customer_key", F.row_number().over(window_customer))

window_product = Window.orderBy("product_id")
dim_product = products_silver.select(
    "product_id",
    "product_category_name",
    "product_category_name_english",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
).dropDuplicates().withColumn("product_key", F.row_number().over(window_product))

window_seller = Window.orderBy("seller_id")
dim_seller = sellers_silver.select(
    "seller_id",
    "seller_zip_code_prefix",
    "seller_city",
    "seller_state"
).dropDuplicates().withColumn("seller_key", F.row_number().over(window_seller))

window_status = Window.orderBy("order_status")
dim_order_status = orders_silver.select("order_status").dropDuplicates().withColumn("order_status_key", F.row_number().over(window_status))

# COMMAND ----------

purchase_dates = orders_silver.select(F.to_date("order_purchase_timestamp").alias("full_date")).where("full_date is not null")
delivered_dates = orders_silver.select(F.to_date("order_delivered_customer_date").alias("full_date")).where("full_date is not null")
estimated_dates = orders_silver.select(F.to_date("order_estimated_delivery_date").alias("full_date")).where("full_date is not null")

dim_date = (
    purchase_dates.union(delivered_dates).union(estimated_dates).dropDuplicates()
    .withColumn("date_key", F.date_format("full_date", "yyyyMMdd").cast("int"))
    .withColumn("day", F.dayofmonth("full_date"))
    .withColumn("month", F.month("full_date"))
    .withColumn("quarter", F.quarter("full_date"))
    .withColumn("year", F.year("full_date"))
    .withColumn("day_of_week", F.date_format("full_date", "EEEE"))
)

# COMMAND ----------

fact_order_items = (
    order_items
    .join(orders_silver.select("order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"), "order_id", "left")
    .join(dim_customer.select("customer_key", "customer_id"), "customer_id", "left")
    .join(dim_product.select("product_key", "product_id"), "product_id", "left")
    .join(dim_seller.select("seller_key", "seller_id"), "seller_id", "left")
    .join(dim_order_status, "order_status", "left")
    .withColumn("full_date", F.to_date("order_purchase_timestamp"))
    .join(dim_date.select("date_key", "full_date"), "full_date", "left")
    .withColumn("total_amount", F.col("price") + F.col("freight_value"))
    .withColumn("delivery_days", F.datediff("order_delivered_customer_date", "order_purchase_timestamp"))
    .withColumn("is_delayed", F.when(F.col("order_delivered_customer_date") > F.col("order_estimated_delivery_date"), 1).otherwise(0))
    .withColumn("order_item_key", F.row_number().over(Window.orderBy("order_id", "order_item_id")))
    .select("order_item_key", "order_id", "order_item_id", "customer_key", "product_key", "seller_key", "date_key", "order_status_key", "price", "freight_value", "total_amount", "delivery_days", "is_delayed")
)

fact_payments = (
    payments
    .join(orders_silver.select("order_id", "customer_id", "order_status", "order_purchase_timestamp"), "order_id", "left")
    .join(dim_customer.select("customer_key", "customer_id"), "customer_id", "left")
    .join(dim_order_status, "order_status", "left")
    .withColumn("full_date", F.to_date("order_purchase_timestamp"))
    .join(dim_date.select("date_key", "full_date"), "full_date", "left")
    .withColumn("payment_key", F.row_number().over(Window.orderBy("order_id", "payment_sequential")))
    .select("payment_key", "order_id", "payment_sequential", "customer_key", "date_key", "order_status_key", "payment_type", "payment_installments", "payment_value")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save Gold Tables as Delta

# COMMAND ----------

for name, df in {
    "dim_customer": dim_customer,
    "dim_product": dim_product,
    "dim_seller": dim_seller,
    "dim_date": dim_date,
    "dim_order_status": dim_order_status,
    "fact_order_items": fact_order_items,
    "fact_payments": fact_payments,
}.items():
    df.write.format("delta").mode("overwrite").save(f"{gold_path}/{name}")
    print(f"Saved {name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Example Analytics Query

# COMMAND ----------

fact_order_items.createOrReplaceTempView("fact_order_items")
dim_date.createOrReplaceTempView("dim_date")
dim_product.createOrReplaceTempView("dim_product")

spark.sql("""
SELECT
    d.year,
    d.month,
    ROUND(SUM(f.total_amount), 2) AS monthly_revenue
FROM fact_order_items f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month
""").show()
