@echo off
echo ============================================
echo    Telegram Account Warmer V5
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

echo Запускаем консольный режим...
.venv\Scripts\python.exe account_warmer_v5.py
pause