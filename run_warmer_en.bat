@echo off
chcp 65001 >nul
echo ============================================
echo    Telegram Account Warmer V5 - Console
echo ============================================
echo.
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup_en.bat first to install
    pause
    exit /b 1
)

echo Starting console mode...
.venv\Scripts\python.exe account_warmer_v5.py
pause