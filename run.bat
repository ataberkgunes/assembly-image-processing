@echo off
setlocal

cd /d "%~dp0"

echo ========================================
echo ASSEMBLY IMAGE PROCESSING
echo ========================================
echo.

python --version >nul 2>&1

if errorlevel 1 (
    echo Error: Python is not installed.
    pause
    exit /b 1
)

python -c "import PIL; import tkinter" >nul 2>&1

if errorlevel 1 (
    echo Error: Required Python dependencies are missing.
    echo Run: python -m pip install -r requirements.txt
    pause
    exit /b 1
)

echo Building application...

call build.bat

if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Starting application...

python app.py

if errorlevel 1 (
    echo Application failed.
    pause
    exit /b 1
)

endlocal