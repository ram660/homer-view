# HomeView AI - Simple Startup Script

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "  HomeView AI Platform Startup" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check directories exist
if (-not (Test-Path "backend")) {
    Write-Host "Error: backend directory not found!" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path "frontend")) {
    Write-Host "Error: frontend directory not found!" -ForegroundColor Red
    exit 1
}

Write-Host "Starting Backend API on port 8000..." -ForegroundColor Green
Write-Host "Starting Frontend UI on port 3000..." -ForegroundColor Green
Write-Host ""

# Start backend
$backendPath = Resolve-Path "backend"
$backendCmd = "cd '$backendPath'; `$env:PYTHONPATH='$backendPath'; python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

# Wait 2 seconds
Start-Sleep -Seconds 2

# Start frontend
$frontendCmd = "cd frontend; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd

Write-Host ""
Write-Host "✓ Backend starting: http://localhost:8000" -ForegroundColor Green
Write-Host "✓ Frontend starting: http://localhost:3000" -ForegroundColor Green
Write-Host "✓ API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Both servers launched in separate windows!" -ForegroundColor Yellow
Write-Host "Close the windows to stop the servers." -ForegroundColor Yellow
Write-Host ""
