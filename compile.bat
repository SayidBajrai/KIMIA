@echo off
REM ===========================================================================
REM Molecular — Compile Script (Windows / PyInstaller)
REM ===========================================================================
REM Packages the application into a standalone Windows executable.
REM ===========================================================================

setlocal enabledelayedexpansion

title Molecular Compile

echo.
echo ==========================================================================
echo  Molecular — Compiling Windows Executable
echo ==========================================================================
echo.

:: --- Configuration ----------------------------------------------------------
set "VENV_DIR=%~dp0.venv"
set "APP_DIR=%~dp0"
set "DIST_DIR=%~dp0dist"
set "BUILD_DIR=%~dp0build"
set "APP_NAME=Molecular"

:: --- Validate virtual environment -------------------------------------------
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo [FAIL] Virtual environment not found.
    echo        Please run setup.bat first.
    pause
    exit /b 1
)

call "%VENV_DIR%\Scripts\activate.bat"

:: --- Verify PyInstaller ----------------------------------------------------
where pyinstaller >nul 2>nul
if !errorlevel! neq 0 (
    echo [FAIL] PyInstaller not found.
    echo        Install it with: pip install pyinstaller
    pause
    exit /b 1
)

:: --- Clean previous builds --------------------------------------------------
echo [1/5] Cleaning previous builds...
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
echo   [OK]

:: --- Ensure settings.json exists --------------------------------------------
echo [2/5] Preparing settings.json...
if not exist "%APP_DIR%instance" mkdir "%APP_DIR%instance"
if not exist "%APP_DIR%instance\settings.json" (
    if exist "%APP_DIR%settings.json.example" (
        copy /y "%APP_DIR%settings.json.example" "%APP_DIR%instance\settings.json" >nul
        echo   [OK] Created instance\settings.json from settings.json.example
    ) else (
        echo   [WARN] settings.json.example not found — AI settings must be configured manually.
    )
) else (
    echo   [OK] Using existing instance\settings.json
)

:: --- Build TailwindCSS -----------------------------------------------------
echo [3/5] Building TailwindCSS for production...
where npm >nul 2>nul
if !errorlevel! equ 0 (
    cd /d "%APP_DIR%"
    call npm run tailwind:build
    echo   [OK]
) else (
    echo   [SKIP] npm not found — using existing CSS.
)

:: --- Run PyInstaller --------------------------------------------------------
echo [4/5] Running PyInstaller...
cd /d "%APP_DIR%"

pyinstaller ^
    --name "%APP_NAME%" ^
    --onedir ^
    --windowed ^
    --add-data "kimia/app/templates;kimia/app/templates" ^
    --add-data "kimia/app/static;kimia/app/static" ^
    --add-data "kimia;kimia" ^
    --hidden-import flask ^
    --hidden-import jinja2 ^
    --hidden-import werkzeug ^
    --collect-data flask ^
    run.py

if !errorlevel! neq 0 (
    echo   [FAIL] PyInstaller failed.
    pause
    exit /b 1
)
echo   [OK]

:: --- Copy additional assets -------------------------------------------------
echo [5/5] Copying additional assets...
if exist "%APP_DIR%instance" (
    xcopy /e /i /y "%APP_DIR%instance" "%DIST_DIR%\%APP_NAME%\instance" >nul 2>&1
)
if exist "%APP_DIR%settings.json.example" (
    copy /y "%APP_DIR%settings.json.example" "%DIST_DIR%\%APP_NAME%\settings.json.example" >nul
)
echo   [OK] instance\ (data + settings.json) and settings.json.example copied

:: --- Done -------------------------------------------------------------------
echo.
echo ==========================================================================
echo  Compilation complete!
echo.
echo  Executable located at:
echo      %DIST_DIR%\%APP_NAME%\%APP_NAME%.exe
echo.
echo  Note: Edit instance\settings.json to add your AI API keys.
echo        Use settings.json.example as a reference for available profiles
echo        (DeepSeek V4 Pro, V4 Flash, OpenAI GPT-4o, etc.).
echo ==========================================================================
echo.

call "%VENV_DIR%\Scripts\deactivate.bat" 2>nul
pause
