@echo off
chcp 65001 >nul
title Hamster Padel - EXE Builder

cd /d "%~dp0"

echo ==========================================
echo       Сборка Hamster Padel в EXE
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ОШИБКА: Python не найден.
    echo Установите Python 3 с сайта https://www.python.org/
    echo При установке отметьте Add Python to PATH.
    pause
    exit /b 1
)

echo [1/3] Установка зависимостей...
python -m pip install --upgrade pip
if errorlevel 1 goto error
python -m pip install -r requirements.txt
if errorlevel 1 goto error
python -m pip install pyinstaller
if errorlevel 1 goto error

echo.
echo [2/3] Сборка приложения...
python -m PyInstaller --clean --noconfirm --onefile --windowed ^
  --name HamsterPadel ^
  --add-data "court_background.png;." ^
  --add-data "hamster_left.png;." ^
  --add-data "hamster_right.png;." ^
  --add-data "acorn.png;." ^
  main.py
if errorlevel 1 goto error

echo.
echo [3/3] Готово!
echo EXE находится в папке:
echo %CD%\dist\HamsterPadel.exe
echo.
pause
exit /b 0

:error
echo.
echo СБОРКА НЕ УДАЛАСЬ. Проверьте сообщения выше.
pause
exit /b 1
