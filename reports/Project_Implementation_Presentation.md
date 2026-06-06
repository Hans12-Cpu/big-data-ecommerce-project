# Big Data E-Commerce Analytics

## Dataset
- Source: Kaggle Olist Brazilian E-Commerce Public Dataset
- Main fact table: order items
- Raw item rows: 112,650

## Tools
- Pig: ingestion and cleaning script in `pig/clean_orders.pig`
- Hive: database, tables, joins, and summary queries in `hive/ecommerce_hive.sql`
- PySpark: runnable analytics in `scripts/run_pipeline.py`

## Six Problem Statements
1. Monthly revenue and order trends
2. Top product categories by revenue
3. Delivery performance by state
4. Missing-value percentage detection
5. Seasonal quarter comparison
6. High-value order anomaly detection

## Result Highlights
- Clean integrated rows: 110,189
- Delivered orders analyzed: 96,470
- Total revenue: 15,418,394.83
- Average delivery days: 12.41
- High-value anomalies: 1,698

## Conclusion
The project demonstrates ingestion, cleaning, warehousing-style joins, and Spark analytics on a 100k+ record retail dataset.
