@echo off
echo ====================================
echo   HomeView AI Platform Startup
echo ====================================
echo.
echo Starting Backend API on port 8000...
echo Starting Frontend UI on port 3000...
echo.
echo Press Ctrl+C in each window to stop
echo ====================================
echo.

REM Start backend in a new window
start "HomeView Backend" cmd /k "set ROOT=%cd% && cd backend && set PYTHONPATH=%ROOT%\backend && python -m uvicorn --app-dir %ROOT%\backend api.main:app --reload --host 0.0.0.0 --port 8000"

REM Start frontend in a new window  
start "HomeView Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ✓ Backend starting: http://localhost:8000
echo ✓ Frontend starting: http://localhost:3000
echo ✓ API Docs: http://localhost:8000/docs
echo.
echo Both servers launched in separate windows!
echo Close the windows to stop the servers.
