@echo off
chcp 65001 >nul
echo ============================================
echo    Telegram Account Warmer V5 - Setup
echo ============================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: Python is not installed!
    echo.
    echo Installation options:
    echo 1. Automatic installation (via winget)
    echo 2. Manual installation from python.org
    echo.
    choice /c 12 /m "Choose installation method (1-auto, 2-manual)"
    
    if errorlevel 2 (
        echo.
        echo Open https://python.org/downloads/
        echo Download latest Python version
        echo IMPORTANT: Check "Add Python to PATH" during installation
        echo After installation, run setup.bat again
        pause
        exit /b 1
    )
    
    if errorlevel 1 (
        echo.
        echo Installing Python automatically...
        winget install Python.Python.3.12 --silent --accept-source-agreements --accept-package-agreements
        if errorlevel 1 (
            echo ERROR: Failed to install Python automatically
            echo Try manual installation from python.org
            pause
            exit /b 1
        )
        echo Python installed! Restarting setup automatically...
        echo.
        REM Refresh environment variables
        set PATH=%PATH%;C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\Scripts\;C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\
        REM Continue with installation
        goto :continue_setup
    )
)

:continue_setup
echo Python found:
python --version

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
echo    Installation completed successfully!
echo ============================================
echo.
echo Now you can run:
echo - run_gui.bat (for graphical interface)
echo - run_warmer.bat (for console mode)
echo.
pause