@echo off
REM ===========================================================================
REM Molecular — E2E Test Runner (Windows)
REM ===========================================================================
REM Runs the comprehensive Playwright E2E test suite on example projects.
REM Tests ALL features: auth, projects, proteins, 3D viewer, analysis,
REM design/mutations, experiments, simulation, settings, teams, export, UI.
REM ===========================================================================

setlocal enabledelayedexpansion

title Molecular E2E Tests

echo.
echo ==========================================================================
echo  Molecular — E2E Test Suite
echo  Comprehensive Playwright Tests for Example Projects
echo ==========================================================================
echo.

set "APP_DIR=%~dp0.."
set "VENV_DIR=%APP_DIR%\.venv"

:: --- Step 1: Ensure virtual environment ------------------------------------
if not exist "%VENV_DIR%" (
    echo [FAIL] Virtual environment not found. Run setup.bat first.
    pause
    exit /b 1
)

:: --- Step 2: Activate virtual environment ----------------------------------
echo [1/4] Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"
if errorlevel 1 (
    echo [FAIL] Could not activate virtual environment.
    pause
    exit /b 1
)
echo   [OK]

:: --- Step 3: Ensure Playwright + psutil are installed ----------------------
echo [2/4] Checking test dependencies...
pip install playwright psutil -q 2>&1 | findstr /V "^$" >nul
if errorlevel 1 (
    echo   [WARN] Install issues; continuing...
) else (
    echo   [OK]
)

:: Install Playwright browsers if missing
echo [3/4] Ensuring Playwright browsers are installed...
python -m playwright install chromium 2>&1 | findstr /V "^$" >nul
if errorlevel 1 (
    echo   [WARN] Could not install Playwright browsers. Try: python -m playwright install chromium
) else (
    echo   [OK]
)

:: --- Step 4: Run the E2E test suite ----------------------------------------
echo [4/4] Running E2E test suite...
echo.
cd /d "%APP_DIR%"
python tests\test_case.py
set TEST_EXIT_CODE=!errorlevel!

echo.
if !TEST_EXIT_CODE! equ 0 (
    echo ==========================================================================
    echo  All E2E tests PASSED.
    echo ==========================================================================
) else (
    echo ==========================================================================
    echo  Some E2E tests FAILED. Check reports in test_results/.
    echo ==========================================================================
)

:: --- Cleanup ----------------------------------------------------------------
call "%VENV_DIR%\Scripts\deactivate.bat" 2>nul

echo.
pause
exit /b %TEST_EXIT_CODE%
