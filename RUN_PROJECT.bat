@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\run_project.ps1"
pause
