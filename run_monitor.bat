@echo off
echo ============================================
echo   Telegram Code Monitor
echo ============================================
echo.
cd /d "%~dp0"
.venv\Scripts\python.exe telegram_code_monitor.py
pause