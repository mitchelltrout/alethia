@echo off
cd /d "%~dp0"

:: Find Python — try the Windows launcher first, then plain python
set PYTHON=
where py >nul 2>&1 && set PYTHON=py
if not defined PYTHON (
    where python >nul 2>&1 && set PYTHON=python
)
if not defined PYTHON (
    echo ERROR: Python not found. Install from https://python.org and try again.
    pause
    exit /b 1
)

:: Check for a valid venv (not just the folder)
if not exist venv\Scripts\python.exe (
    if exist venv rmdir /s /q venv
    echo Creating virtual environment...
    %PYTHON% -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment.
        pause
        exit /b 1
    )
)

echo Installing dependencies...
venv\Scripts\pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo Starting Alethia server...
venv\Scripts\python server.py %*
