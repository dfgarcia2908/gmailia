@echo off
cd /d "%~dp0"
title Crear boton en el escritorio

echo Creando accesos directos en el Escritorio...
echo.

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$dir = '%CD%';" ^
  "$desk = [Environment]::GetFolderPath('Desktop');" ^
  "$ws = New-Object -ComObject WScript.Shell;" ^
  "$s1 = $ws.CreateShortcut((Join-Path $desk 'Gmail IA.lnk'));" ^
  "$s1.TargetPath = (Join-Path $dir 'Abrir Gmail IA.bat');" ^
  "$s1.WorkingDirectory = $dir;" ^
  "$s1.Description = 'Abrir interfaz Gmail IA (Streamlit)';" ^
  "$s1.IconLocation = 'imageres.dll,109';" ^
  "$s1.Save();" ^
  "$s2 = $ws.CreateShortcut((Join-Path $desk 'Clasificador Gmail.lnk'));" ^
  "$s2.TargetPath = (Join-Path $dir 'lanzador.bat');" ^
  "$s2.WorkingDirectory = $dir;" ^
  "$s2.Description = 'Clasificador automatico de correos';" ^
  "$s2.IconLocation = 'imageres.dll,15';" ^
  "$s2.Save();" ^
  "Write-Host 'Listo:' (Join-Path $desk 'Gmail IA.lnk');" ^
  "Write-Host 'Listo:' (Join-Path $desk 'Clasificador Gmail.lnk')"

echo.
echo Hecho. En tu Escritorio veras:
echo   - Gmail IA          (interfaz web)
echo   - Clasificador Gmail (daemon en segundo plano)
echo.
pause
