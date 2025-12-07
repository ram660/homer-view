# HomeView AI - Local Development Startup (No Docker)
# Starts both backend (Python) and frontend (npm) together

Write-Host "Starting HomeView AI..." -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python not found. Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Check if in correct directory
if (-not (Test-Path "backend") -or -not (Test-Path "frontend")) {
    Write-Host "Error: Must run from project root directory" -ForegroundColor Red
    exit 1
}

# 1. Start Backend (Python/Uvicorn)
Write-Host "[1/2] Starting Backend Server..." -ForegroundColor Yellow

$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    Set-Location backend
    python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
}

Write-Host "Backend starting on http://localhost:8000" -ForegroundColor Green
Write-Host "Job ID: $($backendJob.Id)" -ForegroundColor Gray
Write-Host ""

# Wait for backend to initialize
Write-Host "Waiting for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 3

# 2. Start Frontend (npm/Vite)
Write-Host "[2/2] Starting Frontend Server..." -ForegroundColor Yellow

Push-Location frontend

# Install dependencies if needed
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Gray
    npm install
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " HomeView AI Running" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend Job ID: $($backendJob.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "To stop:" -ForegroundColor Yellow
Write-Host "  1. Press Ctrl+C (stops frontend)" -ForegroundColor Yellow
Write-Host "  2. Run: .\stop.ps1 (stops backend)" -ForegroundColor Yellow
Write-Host ""

# Start frontend (this will block)
npm run dev

# When frontend exits (Ctrl+C), remind about backend
Pop-Location
Write-Host ""
Write-Host "Frontend stopped." -ForegroundColor Yellow
Write-Host "Backend is still running (Job ID: $($backendJob.Id))" -ForegroundColor Yellow
Write-Host "Run .\stop.ps1 to stop the backend" -ForegroundColor Yellow
