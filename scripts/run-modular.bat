@echo off
cd /d %~dp0\..\src\modular
if exist ..\..\.venv\Scripts\activate.bat call ..\..\.venv\Scripts\activate.bat
python main.py
pause
