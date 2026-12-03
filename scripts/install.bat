@echo off
REM Instalador "un click" para Windows
setlocal
cd /d %~dp0\..

echo == Cronicas de Bruma - Instalador ==
where python >nul 2>nul
if errorlevel 1 (
  echo Error: Python no encontrado. Instala Python 3 y marca "Add to PATH".
  pause
  exit /b 1
)

python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if exist requirements.txt pip install -r requirements.txt

echo.
echo Instalacion completada.
echo Ejecuta:
echo   scripts\run.bat
echo   scripts\run-curses.bat
pause
