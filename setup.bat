@echo off
REM ===========================================================================
REM KIMIA - Setup Script (Windows)
REM ===========================================================================
REM Creates a virtual environment, installs dependencies, creates the
REM instance/data directory, and sets up TailwindCSS.
REM ===========================================================================

setlocal enabledelayedexpansion

title KIMIA Setup

echo.
echo ==========================================================================
echo  KIMIA - AI-Powered Chemistry Research Platform
echo  Setup Script
echo ==========================================================================
echo.

:: --- Configuration ----------------------------------------------------------
set "VENV_DIR=.venv"
set "APP_DIR=%~dp0"

:: --- Step 1: Create virtual environment -------------------------------------
echo [1/7] Creating virtual environment...
if exist "%VENV_DIR%" (
    echo   [SKIP] Virtual environment already exists at %VENV_DIR%\
) else (
    python -m venv "%VENV_DIR%"
    if !errorlevel! neq 0 (
        echo   [FAIL] Could not create virtual environment. Is Python 3.12+ installed?
        pause
        exit /b 1
    )
    echo   [OK]
)

:: --- Step 2: Activate & upgrade pip -----------------------------------------
echo [2/7] Activating environment and upgrading pip...
call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip >nul 2>&1
if !errorlevel! neq 0 (
    echo   [WARN] Could not upgrade pip; continuing...
) else (
    echo   [OK]
)

:: --- Step 3: Install Python dependencies ------------------------------------
echo [3/7] Installing Python dependencies...
pip install -r "%APP_DIR%requirements.txt"
if !errorlevel! neq 0 (
    echo   [FAIL] pip install failed.
    pause
    exit /b 1
)
echo   [OK]

:: --- Step 4: Install TailwindCSS (Node.js) ----------------------------------
echo [4/7] Installing TailwindCSS dependencies...
where npm >nul 2>nul
if !errorlevel! equ 0 (
    cd /d "%APP_DIR%"
    call npm install --no-audit --no-fund >nul 2>&1
    if exist "node_modules" (
        echo   [OK]
        echo [4b/7] Building TailwindCSS stylesheet...
        call npm run tailwind:dev >nul 2>&1
        if exist "%APP_DIR%kimia\app\static\css\output.css" (
            echo   [OK]
        ) else (
            echo   [WARN] TailwindCSS build could not generate output.css; continuing...
        )
    ) else (
        echo   [WARN] npm install failed. You can run manually:
        echo          cd %APP_DIR%
        echo          npm install
        echo          npm run tailwind:dev
    )
) else (
    echo   [SKIP] Node.js / npm not found. Install Node.js and run:
    echo          cd %APP_DIR%
    echo          npm install
    echo          npm run tailwind:dev
)

:: --- Step 5: Create instance and data directories ---------------------------
echo [5/7] Creating instance/data directories...
if not exist "%APP_DIR%instance" mkdir "%APP_DIR%instance"
if not exist "%APP_DIR%instance\data" mkdir "%APP_DIR%instance\data"
if not exist "%APP_DIR%instance\settings.json" (
    if exist "%APP_DIR%settings.json.example" (
        copy /y "%APP_DIR%settings.json.example" "%APP_DIR%instance\settings.json" >nul
        echo   [OK] Created instance\settings.json from settings.json.example
    ) else (
        echo   [OK]
    )
) else (
    echo   [OK]
)

:: --- Step 6: Load example showcase projects ---------------------------------
echo [6/7] Loading example projects...
python "%APP_DIR%load_examples.py"
if !errorlevel! neq 0 (
    echo   [WARN] Could not load example projects. Run manually:
    echo          python load_examples.py
) else (
    echo   [OK]
)

:: --- Done -------------------------------------------------------------------
echo.
echo ==========================================================================
echo  Setup complete!
echo.
echo  Run the application:
echo      start.bat
echo ==========================================================================
echo.

call "%VENV_DIR%\Scripts\deactivate.bat" 2>nul
pause
