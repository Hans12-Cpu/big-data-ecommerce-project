# Big Data E-Commerce Analytics Project

This project implements the PDF assignment with a Kaggle dataset, a runnable local PySpark pipeline, an advanced analytics website, and a presentation deck.

## Dataset

Kaggle dataset: `olistbr/brazilian-ecommerce`

The main transaction table is `olist_order_items_dataset.csv`, which has more than 100,000 rows. The project also joins orders, customers, products, payments, and category translations.

## Tools Covered

- Pig: `pig/clean_orders.pig`
- Hive: `hive/ecommerce_hive.sql`
- PySpark: `scripts/run_pipeline.py` using Spark SQL temp views and parquet for the local runnable demo
- Advanced website dashboard: `dashboard.html`
- Report output: `reports/Big_Data_Ecommerce_Project_Report.pdf`
- Presentation deck: `reports/Big_Data_Ecommerce_Project_Presentation.pptx`
- Presentation notes: `reports/Project_Implementation_Presentation.md`

## Six Problem Statements

1. Analyze monthly revenue and order trends.
2. Find top product categories by revenue.
3. Compare delivery performance across customer states.
4. Detect null percentages in important fields.
5. Compare seasonal/quarterly revenue.
6. Detect high-value order anomalies.

## Run

From PowerShell:

To run only the website dashboard:

```powershell
cd "C:\Users\LENOVO\Documents\New project\big_data_ecommerce_project"
powershell -ExecutionPolicy Bypass -File .\start_website.ps1
```

Or double-click:

```text
C:\Users\LENOVO\Documents\New project\big_data_ecommerce_project\START_WEBSITE.bat
```

To rebuild the Spark pipeline and then start the dashboard:

```powershell
cd "C:\Users\LENOVO\Documents\New project\big_data_ecommerce_project"
powershell -ExecutionPolicy Bypass -File .\run_project.ps1
```

This rebuilds the analytics outputs and opens a local dashboard in your browser.

For a double-click option, open:

```text
C:\Users\LENOVO\Documents\New project\big_data_ecommerce_project\RUN_PROJECT.bat
```

If you only want to regenerate the PDF/PPTX without starting the dashboard:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all.ps1
```

Or run the PySpark script directly:

```powershell
& "C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" scripts\run_pipeline.py
```

## Outputs

- Clean CSV/parquet data: `data/clean/`
- Result CSVs: `outputs/`
- Website data JSON: `outputs/dashboard_data.json`
- 1,500-row cleaned website sample: `outputs/cleaned_sample_1500.csv`
- Charts: `charts/`
- Final PDF report: `reports/Big_Data_Ecommerce_Project_Report.pdf`
- Final PPTX presentation: `reports/Big_Data_Ecommerce_Project_Presentation.pptx`
- Presentation notes: `reports/Project_Implementation_Presentation.md`
- Local dashboard: `dashboard.html`

## Optional Hadoop Commands

If your local Hadoop/Hive/Pig installation is configured, load raw data into HDFS:

```powershell
hadoop fs -mkdir -p /bigdata/ecommerce/raw
hadoop fs -put -f data/raw/*.csv /bigdata/ecommerce/raw/
pig pig/clean_orders.pig
hive -f hive/ecommerce_hive.sql
```

The local PySpark runner does not require Hive metastore startup. That keeps the project runnable on Windows even if Hive's Derby metastore jars are not configured.
