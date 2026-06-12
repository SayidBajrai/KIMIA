@echo off
REM ===========================================================================
REM Molecular — Comprehensive E2E Test Runner
REM ===========================================================================
REM Runs the Playwright test suite with system resource monitoring.
REM Outputs:
REM   test_results\result_test_case_{datetime}.md
REM   test_results\result_test_case_{datetime}.html
REM ===========================================================================

setlocal enabledelayedexpansion

title Molecular E2E Tests

cd /d "%~dp0"

echo.
echo ==========================================================================
echo  Molecular — E2E Test Suite
echo  Comprehensive Playwright tests with resource monitoring
echo ==========================================================================
echo.

:: --- Configuration ----------------------------------------------------------
set "VENV_DIR=%~dp0.venv"

:: --- Validate virtual environment -------------------------------------------
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo [FAIL] Virtual environment not found. Run setup.bat first.
    pause
    exit /b 1
)

call "%VENV_DIR%\Scripts\activate.bat"

:: --- Verify Playwright ------------------------------------------------------
python -c "from playwright.sync_api import sync_playwright; print('[OK] Playwright ready')" 2>nul
if !errorlevel! neq 0 (
    echo [INFO] Installing Playwright...
    pip install playwright
    python -m playwright install chromium
)

:: --- Verify psutil ----------------------------------------------------------
python -c "import psutil; print('[OK] psutil ready')" 2>nul
if !errorlevel! neq 0 (
    pip install psutil
)

:: --- Ensure results directory -----------------------------------------------
if not exist "test_results" mkdir test_results

:: --- Run tests --------------------------------------------------------------
echo.
echo [1/1] Running E2E test suite...
echo.

python tests\test_case.py

set EXIT_CODE=!errorlevel!

echo.
if !EXIT_CODE! equ 0 (
    echo [OK] All tests passed.
) else (
    echo [WARN] Some tests failed. Check the reports for details.
)

:: --- Show latest reports ----------------------------------------------------
echo.
echo Latest reports:
for /f "delims=" %%f in ('dir /b /o-d test_results\result_test_case_*.md 2^>nul') do (
    echo   Report: test_results\%%f
    goto :found_md
)
:found_md
for /f "delims=" %%f in ('dir /b /o-d test_results\result_test_case_*.html 2^>nul') do (
    echo   HTML:   test_results\%%f
    goto :found_html
)
:found_html
echo.

call "%VENV_DIR%\Scripts\deactivate.bat" 2>nul

if !EXIT_CODE! neq 0 (
    echo Some tests failed. Review the reports above.
)

pause
exit /b !EXIT_CODE!
