CREATE DATABASE IF NOT EXISTS ecommerce_project;
USE ecommerce_project;

DROP TABLE IF EXISTS raw_order_items;
CREATE EXTERNAL TABLE raw_order_items (
  order_id STRING,
  order_item_id INT,
  product_id STRING,
  seller_id STRING,
  shipping_limit_date STRING,
  price DOUBLE,
  freight_value DOUBLE
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/bigdata/ecommerce/clean/order_items_clean';

DROP TABLE IF EXISTS clean_order_items;
CREATE TABLE clean_order_items AS
SELECT
  order_id,
  order_item_id,
  product_id,
  seller_id,
  price,
  freight_value,
  price + freight_value AS item_revenue
FROM raw_order_items
WHERE order_id IS NOT NULL
  AND price > 0
  AND freight_value >= 0;

-- Summary report 1: revenue and rows.
SELECT
  COUNT(*) AS item_rows,
  ROUND(SUM(item_revenue), 2) AS total_revenue,
  ROUND(AVG(item_revenue), 2) AS avg_item_revenue
FROM clean_order_items;

-- Summary report 2: top sellers by revenue.
SELECT seller_id, COUNT(*) AS item_rows, ROUND(SUM(item_revenue), 2) AS revenue
FROM clean_order_items
GROUP BY seller_id
ORDER BY revenue DESC
LIMIT 10;

-- The PySpark job creates a richer Hive-compatible table named
-- ecommerce_project.clean_order_items with dates, categories, customer states,
-- delivery days, and payment fields for advanced analysis.
