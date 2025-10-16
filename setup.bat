@echo off
echo ============================================
echo    Установка Telegram Account Warmer V5
echo ============================================
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ВНИМАНИЕ: Python не установлен!
    echo.
    echo Варианты установки:
    echo 1. Автоматическая установка (через winget)
    echo 2. Ручная установка с python.org
    echo.
    choice /c 12 /m "Выберите способ установки (1-автоматически, 2-вручную)"
    
    if errorlevel 2 (
        echo.
        echo Откройте https://python.org/downloads/
        echo Скачайте последнюю версию Python
        echo ВАЖНО: При установке поставьте галочку "Add Python to PATH"
        echo После установки запустите setup.bat заново
        pause
        exit /b 1
    )
    
    if errorlevel 1 (
        echo.
        echo Устанавливаем Python автоматически...
        winget install Python.Python.3.12 --silent --accept-source-agreements --accept-package-agreements
        if errorlevel 1 (
            echo ОШИБКА: Не удалось установить Python автоматически
            echo Попробуйте ручную установку с python.org
            pause
            exit /b 1
        )
        echo Python установлен! Перезапускаем setup...
        echo Закройте это окно и запустите setup.bat заново
        pause
        exit /b 0
    )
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