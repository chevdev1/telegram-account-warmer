@echo off
echo ============================================
echo    Telegram Account Warmer V5 - GUI
echo ============================================
echo.
cd /d "%~dp0"

REM Проверяем существует ли виртуальное окружение
if not exist ".venv\Scripts\python.exe" (
    echo ОШИБКА: Виртуальное окружение не найдено!
    echo Сначала запустите setup.bat для установки
    pause
    exit /b 1
)

echo Запускаем GUI...
.venv\Scripts\python.exe gui_warmer.py
pause