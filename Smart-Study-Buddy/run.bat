@echo off
setlocal enabledelayedexpansion

:: Check if Python is installed
python --version > nul 2>&1
if errorlevel 1 (
    echo Python is not installed. Please install Python 3.8 or higher.
    exit /b 1
)

:: Create and activate virtual environment
echo Creating virtual environment...
if not exist "backend\venv" (
    python -m venv backend\venv
)

:: Activate virtual environment
call backend\venv\Scripts\activate

:: Install requirements
echo Installing requirements...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt

:: Start the backend server
echo Starting backend server...
cd backend
start /B python main.py

:: Wait for backend to start
echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

:: Start the frontend
echo Starting frontend...
cd ..\frontend
start /B python -m http.server 3000

echo.
echo Smart Study Buddy is running!
echo Backend server: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Press Ctrl+C to stop the servers

:: Wait for user input
pause > nul

:: Cleanup
taskkill /F /IM python.exe > nul 2>&1
deactivate

endlocal