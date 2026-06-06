-- Pig ingestion and cleaning flow for the Olist Kaggle e-commerce dataset.
-- Run in Hadoop/Pig after placing raw CSV files in /bigdata/ecommerce/raw.

raw_items = LOAD '/bigdata/ecommerce/raw/olist_order_items_dataset.csv'
  USING PigStorage(',')
  AS (order_id:chararray, order_item_id:int, product_id:chararray, seller_id:chararray,
      shipping_limit_date:chararray, price:double, freight_value:double);

items_no_header = FILTER raw_items BY order_id != 'order_id';
items_valid = FILTER items_no_header BY order_id IS NOT NULL
  AND product_id IS NOT NULL
  AND price > 0
  AND freight_value >= 0;

items_dedup_group = GROUP items_valid BY (order_id, order_item_id);
items_clean = FOREACH items_dedup_group GENERATE FLATTEN(LIMIT items_valid 1);

STORE items_clean INTO '/bigdata/ecommerce/clean/order_items_clean'
  USING PigStorage(',');
