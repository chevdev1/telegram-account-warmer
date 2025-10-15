@echo off
chcp 65001 >nul
echo ============================================
echo    Fix Virtual Environment
echo ============================================
echo.

echo Creating virtual environment...
python -m venv .venv

echo.
echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo.
echo Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo ============================================
echo    Virtual environment fixed!
echo ============================================
echo.
echo Now you can run:
echo - run_gui_en.bat (for GUI)
echo - run_warmer_en.bat (for console)
echo.
pause