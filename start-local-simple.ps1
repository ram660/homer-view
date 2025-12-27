# HomeView AI - Simple Local Startup Script
# Opens separate terminal windows for backend and frontend

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "HomeView AI - Local Development" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path "backend\.env")) {
    Write-Host "ERROR: backend\.env file not found!" -ForegroundColor Red
    Write-Host "   Please create backend\.env with required environment variables:" -ForegroundColor Yellow
    Write-Host "   - GEMINI_API_KEY" -ForegroundColor Yellow
    Write-Host "   - GCP_PROJECT_ID" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

Write-Host "Environment file found" -ForegroundColor Green
Write-Host ""

# Start backend in new terminal
Write-Host "Starting Backend in new terminal..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; Write-Host 'Starting Backend (FastAPI)' -ForegroundColor Cyan; Write-Host 'URL: http://localhost:8000' -ForegroundColor Green; Write-Host 'Docs: http://localhost:8000/docs' -ForegroundColor Green; Write-Host ''; python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"

# Wait a bit
Start-Sleep -Seconds 2

# Start frontend in new terminal
Write-Host "Starting Frontend in new terminal..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; Write-Host 'Starting Frontend (React + Vite)' -ForegroundColor Magenta; Write-Host 'URL: http://localhost:3000' -ForegroundColor Green; Write-Host ''; npm run dev"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Services starting in separate windows!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Access Points:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "TIP: Close the terminal windows to stop the services" -ForegroundColor Yellow
Write-Host ""

