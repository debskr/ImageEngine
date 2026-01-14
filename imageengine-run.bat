@echo off
setlocal

REM Define variables
set "VENV_NAME=imageengine"
set "SCRIPT_NAME=ImageEngine.py"

REM Check if venv exists
if not exist "%VENV_NAME%\Scripts\activate.bat" (
    echo Virtual environment '%VENV_NAME%' not found.
    echo Please run 'imageengine-install.bat' first.
    pause
    exit /b 1
)

REM Activate venv
call "%VENV_NAME%\Scripts\activate.bat"

REM Run application
if exist "%SCRIPT_NAME%" (
    python "%SCRIPT_NAME%"
) else (
    echo Error: %SCRIPT_NAME% not found!
    pause
)

REM Deactivate (optional, as script ends)
call deactivate
