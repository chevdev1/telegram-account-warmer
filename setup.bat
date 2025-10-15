@echo off
echo ============================================
echo    Установка Telegram Account Warmer V5
echo ============================================
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не установлен!
    echo Скачайте Python с https://python.org/downloads/
    echo Убедитесь что при установке выбрали "Add Python to PATH"
    pause
    exit /b 1
)

echo Python найден:
python --version

echo.
echo Создаем виртуальное окружение...
python -m venv .venv

echo.
echo Активируем виртуальное окружение...
call .venv\Scripts\activate.bat

echo.
echo Устанавливаем зависимости...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo ============================================
echo    Установка завершена успешно!
echo ============================================
echo.
echo Теперь можете запускать:
echo - run_gui.bat (для графического интерфейса)
echo - run_warmer.bat (для консольного режима)
echo.
pause