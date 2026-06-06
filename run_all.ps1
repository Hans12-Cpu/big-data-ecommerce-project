$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = "C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$Node = "C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe"
$env:JAVA_HOME = "C:\JAVA\jdk-1.8"
$env:HADOOP_HOME = "C:\hadoop"
$env:PYSPARK_PYTHON = $Python
$env:PYSPARK_DRIVER_PYTHON = $Python
$env:MPLCONFIGDIR = Join-Path $ProjectRoot ".matplotlib"
$env:SPARK_LOCAL_IP = "127.0.0.1"

Write-Host "Running Big Data E-Commerce Project..."
Set-Location $ProjectRoot

if (-not (Test-Path "data\raw\olist_order_items_dataset.csv")) {
  Write-Host "Raw dataset is missing. Downloading from Kaggle..."
  & $Python "scripts\download_dataset.py"
}

& $Python "scripts\run_pipeline.py"
if ($LASTEXITCODE -ne 0) {
  throw "Pipeline failed with exit code $LASTEXITCODE"
}
& $Python "scripts\build_dashboard_data.py"
if ($LASTEXITCODE -ne 0) {
  throw "Dashboard data generation failed with exit code $LASTEXITCODE"
}
& $Python "scripts\create_presentation_images.py"
if ($LASTEXITCODE -ne 0) {
  throw "Presentation image generation failed with exit code $LASTEXITCODE"
}
& $Node "scripts\export_presentation.mjs"
if ($LASTEXITCODE -ne 0) {
  throw "PPTX export failed with exit code $LASTEXITCODE"
}
Write-Host "Done. Open reports\Big_Data_Ecommerce_Project_Report.pdf for the final report."
