@echo off
echo ===================================================
echo Starting Heatwave Prediction System
echo ===================================================

:: 1. Start Backend in a new window
echo Starting Backend Server...
start "Backend API" cmd /k "..\.venv_new\Scripts\activate && python backend/app.py"

:: Wait a moment for backend to initialize
timeout /t 3 /nobreak >nul

:: 2. Start Frontend in a new window
echo Starting Frontend Server...
start "Frontend UI" cmd /k "cd frontend && python -m http.server 3000"

echo.
echo ===================================================
echo Success! The app is running.
echo Please open your browser to: http://localhost:3000
echo ===================================================
echo.
pause
