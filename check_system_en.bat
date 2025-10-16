@echo off
chcp 65001 >nul
echo ============================================
echo    System Check
echo ============================================
echo.

echo Checking Python...
python --version
if errorlevel 1 (
    echo [X] Python NOT installed or not in PATH
    goto :error
) else (
    echo [OK] Python installed
)

echo.
echo Checking pip...
python -m pip --version
if errorlevel 1 (
    echo [X] pip not working
    goto :error
) else (
    echo [OK] pip working
)

echo.
echo Checking virtual environment...
if exist ".venv\Scripts\python.exe" (
    echo [OK] Virtual environment found
    call .venv\Scripts\activate.bat
    echo.
    echo Checking installed libraries...
    python -c "import telethon; print('[OK] telethon:', telethon.__version__)"
    python -c "import socks; print('[OK] PySocks installed')"
    python -c "import tkinter; print('[OK] tkinter working')"
) else (
    echo [X] Virtual environment not found
    echo.
    echo SOLUTIONS:
    echo 1. Run setup_en.bat again
    echo 2. Run fix_venv.bat to create environment
    echo 3. Manual: python -m venv .venv
    goto :error
)

echo.
echo ============================================
echo [OK] All checks passed successfully!
echo You can run run_gui_en.bat or run_warmer_en.bat
echo ============================================
goto :end

:error
echo.
echo ============================================
echo [X] Issues found!
echo Run setup_en.bat to fix
echo ============================================

:end
echo.
pause