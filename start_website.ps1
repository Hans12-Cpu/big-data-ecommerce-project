$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = "C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

Set-Location $ProjectRoot

if (-not (Test-Path "dashboard.html")) {
  throw "dashboard.html was not found in $ProjectRoot"
}

if (-not (Test-Path "outputs\run_summary.txt")) {
  Write-Host "Warning: outputs\run_summary.txt is missing. The dashboard will open, but some generated metrics may be unavailable."
}

if (-not (Test-Path "outputs\dashboard_data.json")) {
  Write-Host "Dashboard data is missing. Building it from the cleaned dataset..."
  & $Python "scripts\build_dashboard_data.py"
}

Write-Host "Starting Big Data dashboard website..."
Write-Host "Open this URL in your browser: http://127.0.0.1:8000/dashboard.html"
& $Python "scripts\serve_dashboard.py"
