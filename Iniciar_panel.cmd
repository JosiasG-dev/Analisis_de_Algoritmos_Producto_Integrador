@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
if errorlevel 1 (
    if exist ".venv" rmdir /s /q ".venv"
    py -m venv .venv
    if errorlevel 1 goto :error
)
".venv\Scripts\python.exe" -c "import matplotlib, psutil, codecarbon, pytest" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :error
)
".venv\Scripts\python.exe" main.py --gui
if errorlevel 1 goto :error
exit /b 0

:error
echo.
echo El panel no se pudo iniciar. Revisa el mensaje anterior y el README.
pause
exit /b 1
