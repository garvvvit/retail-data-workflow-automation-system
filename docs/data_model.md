# Data Model Explanation

## Source Tables

The Olist dataset contains multiple raw source files:

- orders
- customers
- order_items
- order_payments
- products
- sellers
- product_category_translation

These represent operational/source-system style data.

## Target Warehouse Model

The pipeline converts raw data into a star schema.

## Fact Tables

### fact_order_items

This is the main sales fact table. Each row represents one product item inside an order.

Important columns:

- order_item_key
- order_id
- order_item_id
- customer_key
- product_key
- seller_key
- date_key
- order_status_key
- price
- freight_value
- total_amount
- delivery_days
- is_delayed

Business questions answered:

- Monthly revenue
- Product category revenue
- Seller performance
- Customer-state revenue
- Freight cost analysis
- Delay analysis

### fact_payments

This table stores payment-level information.

Important columns:

- payment_key
- order_id
- customer_key
- date_key
- payment_type
- payment_installments
- payment_value

Business questions answered:

- Which payment methods are most used?
- What is total payment value by method?
- How many installments do customers use?

## Dimension Tables

### dim_customer

Customer location and identity information.

### dim_product

Product category and product attribute information.

### dim_seller

Seller location information.

### dim_date

Calendar date attributes such as day, month, quarter, year, and day of week.

### dim_order_status

Order status information such as delivered, shipped, cancelled, unavailable, etc.

## Why Star Schema?

Star schema is useful for analytics because facts store numeric business events, while dimensions store descriptive context. This makes reporting queries easier to write and understand.
