@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\start_website.ps1"
pause
