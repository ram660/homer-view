# Setup Local Environment

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   HomeView AI - Local Environment Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# 1. Backend Setup
Write-Host "🐍 Setting up Backend..." -ForegroundColor Yellow
Push-Location backend

# Check/Create Virtual Env
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..."
    # Try different python commands - Prioritize 'py' launcher to avoid broken PATHs
    if (Get-Command "py" -ErrorAction SilentlyContinue) {
        py -m venv venv
    } elseif (Get-Command "python" -ErrorAction SilentlyContinue) {
        python -m venv venv
    } elseif (Get-Command "python3" -ErrorAction SilentlyContinue) {
        python3 -m venv venv
    } else {
        Write-Error "Python not found! Please install Python 3.10+"
        exit 1
    }
} else {
    Write-Host "Virtual environment found."
}

# Install Dependencies
Write-Host "Installing Python dependencies..."
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt

Pop-Location
Write-Host "✅ Backend setup complete." -ForegroundColor Green
Write-Host ""

# 2. Frontend Setup
Write-Host "⚛️  Setting up Frontend..." -ForegroundColor Yellow
Push-Location frontend

# Install Node Modules
Write-Host "Installing Node.js dependencies..."
npm install

Pop-Location
Write-Host "✅ Frontend setup complete." -ForegroundColor Green
Write-Host ""

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "🎉 Setup Finished Successfully!" -ForegroundColor Green
Write-Host "Run .\start_local.ps1 to start the app." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
