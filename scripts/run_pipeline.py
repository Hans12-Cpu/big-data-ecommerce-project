from __future__ import annotations

import math
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
CHART_DIR = PROJECT_ROOT / "charts"
REPORT_DIR = PROJECT_ROOT / "reports"
WAREHOUSE_DIR = PROJECT_ROOT / "spark_warehouse"


def csv_path(name: str) -> str:
    return str(RAW_DIR / name)


def save_result(df, name: str):
    path = OUTPUT_DIR / f"{name}.csv"
    pdf = df.toPandas()
    pdf.to_csv(path, index=False)
    return pdf


def make_bar_chart(df, x_col: str, y_col: str, title: str, filename: str, rotation: int = 35) -> Path:
    path = CHART_DIR / filename
    labels = df[x_col].fillna("unknown").map(str).tolist()
    values = df[y_col].tolist()
    plt.figure(figsize=(9, 4.8))
    plt.bar(labels, values)
    plt.title(title)
    plt.xticks(rotation=rotation, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def make_line_chart(df, x_col: str, y_col: str, title: str, filename: str) -> Path:
    path = CHART_DIR / filename
    labels = df[x_col].fillna("unknown").map(str).tolist()
    values = df[y_col].tolist()
    plt.figure(figsize=(9, 4.8))
    plt.plot(labels, values, marker="o")
    plt.title(title)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def build_report(summary: dict, chart_paths: list[Path]) -> None:
    report_path = REPORT_DIR / "Big_Data_Ecommerce_Project_Report.pdf"
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(report_path), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)

    story = [
        Paragraph("Big Data Analytics using PySpark, Hive, and Pig", styles["Title"]),
        Paragraph("Kaggle Brazilian E-Commerce Public Dataset by Olist", styles["Heading2"]),
        Paragraph(
            "This project implements a mini big-data pipeline for retail transaction analytics. "
            "The runnable implementation uses PySpark locally and includes Pig Latin and HiveQL scripts "
            "for HDFS ingestion, transformation, warehousing, joins, and grouped reporting.",
            styles["BodyText"],
        ),
        Spacer(1, 0.18 * inch),
        Paragraph("Problem Statements", styles["Heading2"]),
    ]

    problems = [
        "1. Find monthly order and revenue trends.",
        "2. Identify top product categories by revenue.",
        "3. Compare delivery performance by customer state.",
        "4. Detect missing/null data percentages in the integrated table.",
        "5. Compare seasonal revenue across quarters.",
        "6. Detect unusually high-value orders as simple anomalies.",
    ]
    for item in problems:
        story.append(Paragraph(item, styles["BodyText"]))

    table_data = [
        ["Metric", "Value"],
        ["Raw order item rows", f"{summary['raw_item_rows']:,}"],
        ["Clean integrated rows", f"{summary['clean_rows']:,}"],
        ["Delivered orders analyzed", f"{summary['delivered_orders']:,}"],
        ["Total revenue", f"{summary['total_revenue']:,.2f}"],
        ["Average delivery days", f"{summary['avg_delivery_days']:.2f}"],
        ["High-value anomalies", f"{summary['anomaly_count']:,}"],
    ]
    table = Table(table_data, colWidths=[2.7 * inch, 2.4 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
            ]
        )
    )
    story += [Spacer(1, 0.16 * inch), Paragraph("Implementation Output Summary", styles["Heading2"]), table]

    story.append(Spacer(1, 0.18 * inch))
    story.append(Paragraph("Charts and Results", styles["Heading2"]))
    for chart in chart_paths:
        story.append(Paragraph(chart.stem.replace("_", " ").title(), styles["Heading3"]))
        story.append(Image(str(chart), width=6.7 * inch, height=3.55 * inch))
        story.append(Spacer(1, 0.12 * inch))

    story.append(Paragraph("Conclusion", styles["Heading2"]))
    story.append(
        Paragraph(
            "The pipeline shows that e-commerce revenue changes strongly over time, selected categories "
            "dominate sales, delivery performance varies by region, and a small number of orders behave "
            "as high-value anomalies. The same data model can be loaded into Hive for SQL reporting or "
            "processed at larger scale through Spark on HDFS.",
            styles["BodyText"],
        )
    )
    doc.build(story)
    print(f"Report created: {report_path}")


def build_presentation(summary: dict) -> None:
    path = REPORT_DIR / "Project_Implementation_Presentation.md"
    path.write_text(
        f"""# Big Data E-Commerce Analytics

## Dataset
- Source: Kaggle Olist Brazilian E-Commerce Public Dataset
- Main fact table: order items
- Raw item rows: {summary['raw_item_rows']:,}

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
- Clean integrated rows: {summary['clean_rows']:,}
- Delivered orders analyzed: {summary['delivered_orders']:,}
- Total revenue: {summary['total_revenue']:,.2f}
- Average delivery days: {summary['avg_delivery_days']:.2f}
- High-value anomalies: {summary['anomaly_count']:,}

## Conclusion
The project demonstrates ingestion, cleaning, warehousing-style joins, and Spark analytics on a 100k+ record retail dataset.
""",
        encoding="utf-8",
    )
    print(f"Presentation notes created: {path}")


def main() -> None:
    for folder in [CLEAN_DIR, OUTPUT_DIR, CHART_DIR, REPORT_DIR, WAREHOUSE_DIR]:
        folder.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault("PYSPARK_PYTHON", os.sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", os.sys.executable)

    spark = (
        SparkSession.builder.appName("BigDataEcommerceAnalytics")
        .master("local[*]")
        .config("spark.sql.warehouse.dir", str(WAREHOUSE_DIR))
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    orders = spark.read.option("header", True).option("inferSchema", True).csv(csv_path("olist_orders_dataset.csv"))
    items = spark.read.option("header", True).option("inferSchema", True).csv(csv_path("olist_order_items_dataset.csv"))
    products = spark.read.option("header", True).option("inferSchema", True).csv(csv_path("olist_products_dataset.csv"))
    customers = spark.read.option("header", True).option("inferSchema", True).csv(csv_path("olist_customers_dataset.csv"))
    payments = spark.read.option("header", True).option("inferSchema", True).csv(csv_path("olist_order_payments_dataset.csv"))
    translations = spark.read.option("header", True).option("inferSchema", True).csv(csv_path("product_category_name_translation.csv"))

    raw_item_rows = items.count()

    clean_orders = (
        orders.dropDuplicates(["order_id"])
        .filter(F.col("order_status") == "delivered")
        .withColumn("purchase_ts", F.to_timestamp("order_purchase_timestamp"))
        .withColumn("delivered_ts", F.to_timestamp("order_delivered_customer_date"))
        .filter(F.col("purchase_ts").isNotNull() & F.col("delivered_ts").isNotNull())
        .withColumn("delivery_days", F.datediff("delivered_ts", "purchase_ts"))
        .filter(F.col("delivery_days") >= 0)
        .withColumn("order_month", F.date_format("purchase_ts", "yyyy-MM"))
        .withColumn("order_quarter", F.concat(F.year("purchase_ts"), F.lit("-Q"), F.quarter("purchase_ts")))
    )

    payment_summary = payments.groupBy("order_id").agg(
        F.sum("payment_value").alias("payment_value"),
        F.first("payment_type", ignorenulls=True).alias("primary_payment_type"),
        F.count("*").alias("payment_installments_rows"),
    )

    clean = (
        items.dropDuplicates(["order_id", "order_item_id"])
        .filter((F.col("price") > 0) & (F.col("freight_value") >= 0))
        .join(clean_orders, "order_id", "inner")
        .join(customers.select("customer_id", "customer_state", "customer_city"), "customer_id", "left")
        .join(products.select("product_id", "product_category_name"), "product_id", "left")
        .join(translations, "product_category_name", "left")
        .join(payment_summary, "order_id", "left")
        .withColumn("category", F.coalesce("product_category_name_english", "product_category_name", F.lit("unknown")))
        .withColumn("item_revenue", F.col("price") + F.col("freight_value"))
        .select(
            "order_id",
            "order_item_id",
            "customer_state",
            "customer_city",
            "category",
            "order_month",
            "order_quarter",
            "purchase_ts",
            "delivery_days",
            "primary_payment_type",
            "price",
            "freight_value",
            "item_revenue",
            "payment_value",
        )
        .cache()
    )

    clean.write.mode("overwrite").option("header", True).csv(str(CLEAN_DIR / "ecommerce_cleaned_csv"))
    clean.write.mode("overwrite").parquet(str(CLEAN_DIR / "ecommerce_cleaned_parquet"))
    clean.createOrReplaceTempView("clean_order_items")

    monthly = clean.groupBy("order_month").agg(
        F.countDistinct("order_id").alias("orders"),
        F.round(F.sum("item_revenue"), 2).alias("revenue"),
        F.round(F.avg("delivery_days"), 2).alias("avg_delivery_days"),
    ).orderBy("order_month")

    top_categories = clean.groupBy("category").agg(
        F.countDistinct("order_id").alias("orders"),
        F.round(F.sum("item_revenue"), 2).alias("revenue"),
    ).orderBy(F.desc("revenue")).limit(10)

    state_delivery = clean.groupBy("customer_state").agg(
        F.countDistinct("order_id").alias("orders"),
        F.round(F.avg("delivery_days"), 2).alias("avg_delivery_days"),
    ).filter(F.col("orders") >= 100).orderBy(F.desc("avg_delivery_days")).limit(10)

    seasonal = clean.groupBy("order_quarter").agg(
        F.countDistinct("order_id").alias("orders"),
        F.round(F.sum("item_revenue"), 2).alias("revenue"),
    ).orderBy("order_quarter")

    payment_mix = clean.groupBy("primary_payment_type").agg(
        F.countDistinct("order_id").alias("orders"),
        F.round(F.sum("item_revenue"), 2).alias("revenue"),
    ).orderBy(F.desc("orders"))

    required_cols = ["customer_state", "category", "delivery_days", "primary_payment_type", "payment_value"]
    total_rows = clean.count()
    null_rows = []
    for col in required_cols:
        null_count = clean.filter(F.col(col).isNull()).count()
        null_rows.append((col, null_count, round((null_count / total_rows) * 100, 4)))
    nulls_pdf = pd.DataFrame(null_rows, columns=["column_name", "null_count", "null_percentage"])

    order_revenue = clean.groupBy("order_id").agg(
        F.round(F.sum("item_revenue"), 2).alias("order_revenue"),
        F.first("order_month").alias("order_month"),
        F.first("customer_state").alias("customer_state"),
    )
    stats = order_revenue.agg(F.avg("order_revenue").alias("mean"), F.stddev("order_revenue").alias("std")).first()
    threshold = float(stats["mean"] + (3 * stats["std"]))
    anomalies = order_revenue.filter(F.col("order_revenue") > threshold).orderBy(F.desc("order_revenue")).limit(25)

    monthly_pdf = save_result(monthly, "monthly_trends")
    categories_pdf = save_result(top_categories, "top_categories")
    delivery_pdf = save_result(state_delivery, "state_delivery")
    seasonal_pdf = save_result(seasonal, "seasonal_comparison")
    payment_pdf = save_result(payment_mix, "payment_mix")
    nulls_pdf.to_csv(OUTPUT_DIR / "null_percentages.csv", index=False)
    anomalies_pdf = save_result(anomalies, "high_value_anomalies")

    chart_paths = [
        make_line_chart(monthly_pdf, "order_month", "revenue", "Monthly Revenue Trend", "monthly_revenue.png"),
        make_bar_chart(categories_pdf, "category", "revenue", "Top Product Categories by Revenue", "top_categories.png"),
        make_bar_chart(delivery_pdf, "customer_state", "avg_delivery_days", "Slowest Delivery States", "delivery_by_state.png", 0),
        make_bar_chart(seasonal_pdf, "order_quarter", "revenue", "Seasonal Revenue by Quarter", "seasonal_revenue.png"),
        make_bar_chart(payment_pdf, "primary_payment_type", "orders", "Payment Method Mix", "payment_mix.png", 0),
    ]

    aggregate = clean.agg(
        F.count("*").alias("clean_rows"),
        F.countDistinct("order_id").alias("delivered_orders"),
        F.round(F.sum("item_revenue"), 2).alias("total_revenue"),
        F.round(F.avg("delivery_days"), 2).alias("avg_delivery_days"),
    ).first()

    summary = {
        "raw_item_rows": raw_item_rows,
        "clean_rows": int(aggregate["clean_rows"]),
        "delivered_orders": int(aggregate["delivered_orders"]),
        "total_revenue": float(aggregate["total_revenue"]),
        "avg_delivery_days": float(aggregate["avg_delivery_days"]),
        "anomaly_count": int(order_revenue.filter(F.col("order_revenue") > threshold).count()),
        "anomaly_threshold": threshold,
    }

    with (OUTPUT_DIR / "run_summary.txt").open("w", encoding="utf-8") as file:
        for key, value in summary.items():
            if isinstance(value, float) and not math.isnan(value):
                file.write(f"{key}: {value:.2f}\n")
            else:
                file.write(f"{key}: {value}\n")

    build_report(summary, chart_paths)
    build_presentation(summary)
    print("Pipeline completed successfully.")
    print(f"Outputs: {OUTPUT_DIR}")
    print(f"Clean data: {CLEAN_DIR}")
    spark.stop()


if __name__ == "__main__":
    main()
