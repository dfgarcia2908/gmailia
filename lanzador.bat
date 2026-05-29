@echo off
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" gmailia.py
    exit /b %ERRORLEVEL%
)

if exist "venv\Scripts\python.exe" (
    "venv\Scripts\python.exe" gmailia.py
    exit /b %ERRORLEVEL%
)

py -3 gmailia.py
if %ERRORLEVEL% equ 0 exit /b 0

echo No se encontro Python. Instala Python o usa: py -3 gmailia.py
pause
exit /b 1
