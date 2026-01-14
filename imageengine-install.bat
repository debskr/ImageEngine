@echo off
setlocal

echo ------------------------------------------------------------------
echo ImageEngine Installation Script
echo ------------------------------------------------------------------

REM 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in your PATH.
    echo Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

REM 2. Define Environment Name
set "VENV_NAME=imageengine"

REM 3. Create Virtual Environment if it doesn't exist
if exist "%VENV_NAME%" (
    echo Virtual environment '%VENV_NAME%' already exists.
) else (
    echo Creating virtual environment '%VENV_NAME%'...
    python -m venv %VENV_NAME%
    if %errorlevel% neq 0 (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created successfully.
)

REM 4. Activate Venv and Install Dependencies
echo Activating virtual environment and installing dependencies...
call "%VENV_NAME%\Scripts\activate.bat"

if exist "requirements.txt" (
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Failed to install dependencies.
        echo Please check your internet connection or requirements.txt.
        pause
        exit /b 1
    )
    echo Dependencies installed successfully.
) else (
    echo requirements.txt not found! Skipping dependency installation.
)

echo.
echo ------------------------------------------------------------------
echo Installation Complete!
echo You can now run the application using 'imageengine-run.bat'.
echo ------------------------------------------------------------------
pause
