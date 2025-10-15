@echo off
echo ============================================
echo    Telegram Account Warmer V5 - GUI
echo ============================================
echo.
cd /d "%~dp0"
.venv\Scripts\python.exe gui_warmer.py
pause