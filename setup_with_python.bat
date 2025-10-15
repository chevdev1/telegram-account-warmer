@echo off
echo ============================================
echo    ПОЛНАЯ УСТАНОВКА Telegram Account Warmer V5
echo    (включая Python если его нет)
echo ============================================
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python не найден. Устанавливаем автоматически...
    echo.
    
    REM Проверяем наличие winget
    winget --version >nul 2>&1
    if errorlevel 1 (
        echo ОШИБКА: winget не найден (нужна Windows 10/11)
        echo Установите Python вручную с https://python.org/downloads/
        pause
        exit /b 1
    )
    
    echo Устанавливаем Python...
    winget install Python.Python.3.12 --silent --accept-source-agreements --accept-package-agreements
    
    if errorlevel 1 (
        echo ОШИБКА при установке Python
        echo Попробуйте установить вручную с python.org
        pause
        exit /b 1
    )
    
    echo Python установлен! Обновляем PATH...
    call refreshenv
    
    REM Проверяем еще раз
    python --version >nul 2>&1
    if errorlevel 1 (
        echo Перезапустите этот файл после установки Python
        pause
        exit /b 1
    )
)

echo Python найден:
python --version

echo.
echo Запускаем основную установку...
call setup.bat