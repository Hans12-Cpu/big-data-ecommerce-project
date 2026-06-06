$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = "C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

Set-Location $ProjectRoot

Write-Host "Step 1/2: Building the big data outputs..."
powershell -ExecutionPolicy Bypass -File ".\run_all.ps1"

Write-Host "Step 2/2: Starting dashboard server..."
Write-Host "When the server starts, open the printed localhost URL in your browser."
& $Python "scripts\serve_dashboard.py"
