@echo off
setlocal enabledelayedexpansion
title AI Code Explainer - Launcher
cd /d "%~dp0"

echo ==================================================================
echo   AI Code Explainer - Windows Launcher (Was made by Oleh Datsyk)
echo ==================================================================
echo.

REM ---------------------------------------------------------------
REM 1. Verify Python is installed
REM ---------------------------------------------------------------
echo [1/6] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Python was not found on this system.
    echo Please install Python from https://www.python.org/downloads/
    echo IMPORTANT: During installation, check "Add python.exe to PATH".
    echo.
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo       Found Python %PYVER%
echo.

REM ---------------------------------------------------------------
REM 2. Create a virtual environment if it doesn't exist yet
REM ---------------------------------------------------------------
echo [2/6] Checking for virtual environment...
if not exist "venv\Scripts\activate.bat" (
    echo       No virtual environment found. Creating one now...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo       Virtual environment created.
) else (
    echo       Virtual environment already exists.
)
echo.

REM ---------------------------------------------------------------
REM 3. Activate the virtual environment
REM ---------------------------------------------------------------
echo [3/6] Activating virtual environment...
call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo ERROR: Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo       Activated.
echo.

REM ---------------------------------------------------------------
REM 4. Install missing dependencies
REM ---------------------------------------------------------------
echo [4/6] Checking dependencies from requirements.txt...
if not exist "requirements.txt" (
    echo.
    echo ERROR: requirements.txt not found in this folder.
    pause
    exit /b 1
)
pip install -r requirements.txt --quiet --disable-pip-version-check
if errorlevel 1 (
    echo.
    echo ERROR: Failed to install one or more dependencies.
    echo Try running "pip install -r requirements.txt" manually to see details.
    pause
    exit /b 1
)
echo       Dependencies OK.
echo.

REM ---------------------------------------------------------------
REM 5. Verify the .env file exists
REM ---------------------------------------------------------------
echo [5/6] Checking for .env configuration file...
if not exist ".env" (
    echo.
    echo WARNING: No .env file found.
    if exist ".env.example" (
        echo       Creating .env from .env.example...
        copy /y ".env.example" ".env" >nul
        echo.
        echo       A new .env file was created for you.
        echo       You MUST open it and set your real OPENAI_API_KEY
        echo       before the app will work. See INSTRUCTION.md, Step 10.
        echo.
        pause
    ) else (
        echo ERROR: .env.example not found either. Cannot continue.
        pause
        exit /b 1
    )
) else (
    findstr /c:"sk-your-api-key-here" ".env" >nul 2>nul
    if not errorlevel 1 (
        echo.
        echo WARNING: Your .env file still has the placeholder API key.
        echo Please edit .env and set OPENAI_API_KEY to your real key.
        echo See INSTRUCTION.md, Step 10, for how to get one.
        echo.
        pause
    ) else (
        echo       .env file found and looks configured.
    )
)
echo.

REM ---------------------------------------------------------------
REM 6. Launch the application
REM ---------------------------------------------------------------
echo [6/6] Starting AI Code Explainer...
echo.
echo       Once the server starts, open this URL in your browser:
echo       http://127.0.0.1:8000
echo.
echo       Press CTRL+C in this window to stop the server.
echo ============================================
echo.

python app.py

REM If the app exits/crashes, keep the window open so the error is visible.
echo.
echo ============================================
echo The application has stopped.
if errorlevel 1 (
    echo It looks like an error occurred. Scroll up to review the message.
)
echo ============================================
pause
