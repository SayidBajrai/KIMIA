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
echo [1/4] Cleaning previous builds...
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
echo   [OK]

:: --- Build TailwindCSS -----------------------------------------------------
echo [2/4] Building TailwindCSS for production...
where npm >nul 2>nul
if !errorlevel! equ 0 (
    cd /d "%APP_DIR%"
    call npm run tailwind:build
    echo   [OK]
) else (
    echo   [SKIP] npm not found — using existing CSS.
)

:: --- Run PyInstaller --------------------------------------------------------
echo [3/4] Running PyInstaller...
cd /d "%APP_DIR%"

pyinstaller ^
    --name "%APP_NAME%" ^
    --onedir ^
    --windowed ^
    --add-data "molecular/app/templates;molecular/app/templates" ^
    --add-data "molecular/app/static;molecular/app/static" ^
    --add-data "molecular;molecular" ^
    --hidden-import flask ^
    --hidden-import flask_sqlalchemy ^
    --hidden-import sqlalchemy ^
    --hidden-import jinja2 ^
    --hidden-import werkzeug ^
    --collect-data flask ^
    --collect-data flask_sqlalchemy ^
    run.py

if !errorlevel! neq 0 (
    echo   [FAIL] PyInstaller failed.
    pause
    exit /b 1
)
echo   [OK]

:: --- Copy additional assets -------------------------------------------------
echo [4/4] Copying additional assets...
if exist "%APP_DIR%instance" (
    xcopy /e /i /y "%APP_DIR%instance" "%DIST_DIR%\%APP_NAME%\instance" >nul 2>&1
)
echo   [OK]

:: --- Done -------------------------------------------------------------------
echo.
echo ==========================================================================
echo  Compilation complete!
echo.
echo  Executable located at:
echo      %DIST_DIR%\%APP_NAME%\%APP_NAME%.exe
echo.
echo  Note: The executable includes the Flask server and all templates.
echo        A console window will appear on startup (remove --windowed to see
echo        logs).
echo ==========================================================================
echo.

call "%VENV_DIR%\Scripts\deactivate.bat" 2>nul
pause
