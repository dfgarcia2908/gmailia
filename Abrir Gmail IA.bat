@echo off
title Gmail IA - Interfaz web
cd /d "%~dp0"

echo Iniciando Gmail IA en el navegador...
echo Cierra esta ventana con Ctrl+C cuando termines.
echo.

if exist ".venv\Scripts\python.exe" (
    start "" http://localhost:8501
    ".venv\Scripts\python.exe" -m streamlit run app.py
    exit /b %ERRORLEVEL%
)

if exist "venv\Scripts\python.exe" (
    start "" http://localhost:8501
    "venv\Scripts\python.exe" -m streamlit run app.py
    exit /b %ERRORLEVEL%
)

start "" http://localhost:8501
py -3 -m streamlit run app.py
if %ERRORLEVEL% equ 0 exit /b 0

python -m streamlit run app.py
pause
