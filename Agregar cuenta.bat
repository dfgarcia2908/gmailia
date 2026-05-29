@echo off
title Agregar cuenta Gmail
cd /d "%~dp0"

echo.
if not exist "client_secret.json" (
    echo Falta client_secret.json en esta carpeta.
    pause
    exit /b 1
)

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" agregar_cuenta.py
) else (
    py -3 agregar_cuenta.py
)

echo.
pause
