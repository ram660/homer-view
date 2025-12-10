# HomeView AI - Local Development Startup (Separate Terminal Windows)
# Starts backend and frontend in separate visible terminal windows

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

$projectRoot = $PWD

# 1. Start Backend in separate terminal
Write-Host "[1/2] Starting Backend Server..." -ForegroundColor Yellow
Write-Host "Opening backend terminal window..." -ForegroundColor Gray

$backendPath = Join-Path $projectRoot "backend"

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$backendPath'; Write-Host 'Backend Server Starting...' -ForegroundColor Cyan; Write-Host 'Port: 8000' -ForegroundColor Green; Write-Host ''; .\\venv\\Scripts\\python.exe -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"
)

Write-Host "Backend terminal opened" -ForegroundColor Green
Write-Host ""

# Wait for backend to initialize
Write-Host "Waiting for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 4

# 2. Start Frontend in separate terminal
Write-Host "[2/2] Starting Frontend Server..." -ForegroundColor Yellow
Write-Host "Opening frontend terminal window..." -ForegroundColor Gray

$frontendPath = Join-Path $projectRoot "frontend"

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$frontendPath'; if (-not (Test-Path 'node_modules')) { Write-Host 'Installing dependencies...' -ForegroundColor Gray; npm install }; Write-Host 'Frontend Server Starting...' -ForegroundColor Cyan; Write-Host 'Port: 3000' -ForegroundColor Green; Write-Host ''; npm run dev"
)

Write-Host "Frontend terminal opened" -ForegroundColor Green
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " HomeView AI Running" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Both services running in separate windows" -ForegroundColor Yellow
Write-Host ""
Write-Host "To view logs:" -ForegroundColor Gray
Write-Host "  - Check the backend terminal window" -ForegroundColor Gray
Write-Host "  - Check the frontend terminal window" -ForegroundColor Gray
Write-Host ""
Write-Host "To stop:" -ForegroundColor Yellow
Write-Host "  - Close both terminal windows, OR" -ForegroundColor Yellow
Write-Host "  - Run: .\stop.ps1" -ForegroundColor Yellow
Write-Host ""
Write-Host "Ready! Open http://localhost:3000 in your browser" -ForegroundColor Green
