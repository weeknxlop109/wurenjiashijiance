@echo off
title AI Detection System

echo ============================================================
echo           AI Object Detection System
echo ============================================================
echo.

REM Check virtual environment
if not exist "D:\pythonproject\.venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found: D:\pythonproject\.venv
    pause
    exit /b 1
)

REM Check dependencies
echo [CHECK] Checking dependencies...
"D:\pythonproject\.venv\Scripts\python.exe" -c "import flask, flask_cors, PIL, numpy" >nul 2>&1
if errorlevel 1 (
    echo [WARN] Installing dependencies...
    "D:\pythonproject\.venv\Scripts\python.exe" -m pip install flask flask-cors pillow numpy -q
    echo [OK] Dependencies installed
) else (
    echo [OK] Dependencies ready
)

echo.
echo ============================================================
echo           Starting server on port 5050...
echo           URL: http://localhost:5050
echo           (auto-switches to next free port if busy)
echo           Press Ctrl+C to stop
echo ============================================================
echo.

REM Start server via start_server.py (handles port check and browser)
cd /d "D:\pythonproject\wuren"
"D:\pythonproject\.venv\Scripts\python.exe" start_server.py

pause