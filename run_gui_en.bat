@echo off
chcp 65001 >nul
echo ============================================
echo    Telegram Account Warmer V5 - GUI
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

echo Starting GUI...
.venv\Scripts\python.exe gui_warmer.py
pause