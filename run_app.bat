@echo off
echo ========================================
echo Enhanced IPL Match Predictor v2.0.0
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo Python found. Checking dependencies...
echo.

REM Check if pip is available
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

echo Installing/updating dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo WARNING: Some dependencies may not have installed correctly
    echo The application may not work properly
    echo.
    echo Press any key to continue anyway...
    pause >nul
)

echo.
echo Checking for data files...
if not exist "matches.csv" (
    echo WARNING: matches.csv not found
    echo Some features may not work properly
    echo.
)

if not exist "deliveries.csv" (
    echo WARNING: deliveries.csv not found
    echo Player analytics will not be available
    echo.
)

echo.
echo Starting Enhanced IPL Match Predictor...
echo.
echo If the browser doesn't open automatically, go to:
echo http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.

REM Start the Streamlit application
streamlit run Dashboard.py --server.port 8501 --server.headless false

echo.
echo Application stopped.
pause
