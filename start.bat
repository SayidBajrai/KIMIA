@echo off
REM ===========================================================================
REM Molecular � Start Script (Windows)
REM ===========================================================================
REM Activates the virtual environment, launches the Flask development server,
REM and opens the browser.
REM ===========================================================================

setlocal enabledelayedexpansion

title Molecular

echo.
echo ==========================================================================
echo  Molecular � AI-Powered Protein Research Platform
echo  Starting application...
echo ==========================================================================
echo.

:: --- Configuration ----------------------------------------------------------
set "VENV_DIR=%~dp0.venv"
set "APP_DIR=%~dp0"

:: --- Activate virtual environment -------------------------------------------
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo [FAIL] Virtual environment not found.
    echo        Please run setup.bat first.
    pause
    exit /b 1
)

call "%VENV_DIR%\Scripts\activate.bat"

:: --- Set Flask environment --------------------------------------------------
set FLASK_APP=kimia
set FLASK_ENV=development
set MOLECULAR_DEBUG=true

:: --- Launch server ----------------------------------------------------------
echo [OK] Starting Flask development server...
echo.
echo      http://127.0.0.1:5000/  (port from instance\settings.json)
echo.
echo      Press Ctrl+C to stop.
echo.

python "%APP_DIR%run.py"

:: --- Deactivate -------------------------------------------------------------
call "%VENV_DIR%\Scripts\deactivate.bat" 2>nul
pause
