# HomeView AI - Simple Local Start Script
# Starts backend and frontend in separate PowerShell windows

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "============================================"
Write-Host "  HomeView AI - Starting Local Dev"
Write-Host "============================================"
Write-Host ""

# Ensure we are in the project root (must see backend/ and frontend/)
if (-not (Test-Path "backend") -or -not (Test-Path "frontend")) {
    Write-Host "ERROR: backend/ or frontend/ directory not found." -ForegroundColor Red
    Write-Host "Please run this script from the project root directory." -ForegroundColor Yellow
    exit 1
}

# Ensure backend virtual environment exists
if (-not (Test-Path "backend\venv")) {
    Write-Host "ERROR: backend\venv not found." -ForegroundColor Red
    Write-Host "Run setup_local.ps1 first to create the virtual environment and install dependencies." -ForegroundColor Yellow
    exit 1
}

# Ensure frontend dependencies are installed
if (-not (Test-Path "frontend\node_modules")) {
    Write-Host "frontend\node_modules not found. Installing dependencies..." -ForegroundColor Yellow
    Push-Location frontend
    npm install
    Pop-Location
}

# Start backend server
Write-Host "[1/2] Starting backend on http://localhost:8000 ..."
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd backend; .\venv\Scripts\python.exe -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"
)

# Give backend a moment to start
Start-Sleep -Seconds 4

# Start frontend dev server
Write-Host "[2/2] Starting frontend on http://localhost:3000 ..."
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd frontend; npm run dev"
)

Write-Host ""
Write-Host "Backend:  http://localhost:8000"
Write-Host "Frontend: http://localhost:3000"
Write-Host ""
Write-Host "Both servers are starting in their own PowerShell windows." 
Write-Host "Close those windows or press Ctrl+C in them to stop the servers." 
Write-Host ""

# Optionally open the browser to the frontend
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "Done. If your browser did not open, visit http://localhost:3000 manually." 
Write-Host ""
