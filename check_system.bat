@echo off
echo ============================================
echo    Проверка системы
echo ============================================
echo.

echo Проверка Python...
python --version
if errorlevel 1 (
    echo [❌] Python НЕ установлен или не в PATH
    goto :error
) else (
    echo [✅] Python установлен
)

echo.
echo Проверка pip...
python -m pip --version
if errorlevel 1 (
    echo [❌] pip не работает
    goto :error
) else (
    echo [✅] pip работает
)

echo.
echo Проверка виртуального окружения...
if exist ".venv\Scripts\python.exe" (
    echo [✅] Виртуальное окружение найдено
    call .venv\Scripts\activate.bat
    echo.
    echo Проверка установленных библиотек...
    python -c "import telethon; print('[✅] telethon:', telethon.__version__)"
    python -c "import socks; print('[✅] PySocks установлен')"
    python -c "import tkinter; print('[✅] tkinter работает')"
) else (
    echo [❌] Виртуальное окружение не найдено
    echo Запустите setup.bat для установки
    goto :error
)

echo.
echo ============================================
echo [✅] Все проверки пройдены успешно!
echo Можете запускать run_gui.bat или run_warmer.bat
echo ============================================
goto :end

:error
echo.
echo ============================================
echo [❌] Обнаружены проблемы!
echo Запустите setup.bat для исправления
echo ============================================

:end
echo.
pause