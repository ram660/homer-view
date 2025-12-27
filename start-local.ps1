# HomeView AI - Local Development Startup Script
# Starts both backend and frontend for local testing

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🏠 HomeView AI - Local Development" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path "backend\.env")) {
    Write-Host "❌ Error: backend\.env file not found!" -ForegroundColor Red
    Write-Host "   Please create backend\.env with required environment variables:" -ForegroundColor Yellow
    Write-Host "   - GEMINI_API_KEY" -ForegroundColor Yellow
    Write-Host "   - GCP_PROJECT_ID" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

Write-Host "✅ Environment file found" -ForegroundColor Green
Write-Host ""

# Function to check if port is in use
function Test-Port {
    param($Port)
    $connection = Test-NetConnection -ComputerName localhost -Port $Port -WarningAction SilentlyContinue -InformationLevel Quiet
    return $connection
}

# Check if ports are available
Write-Host "🔍 Checking ports..." -ForegroundColor Cyan
if (Test-Port 8000) {
    Write-Host "⚠️  Warning: Port 8000 (backend) is already in use" -ForegroundColor Yellow
    Write-Host "   Kill the process or the backend will fail to start" -ForegroundColor Yellow
}
if (Test-Port 3000) {
    Write-Host "⚠️  Warning: Port 3000 (frontend) is already in use" -ForegroundColor Yellow
    Write-Host "   Kill the process or the frontend will fail to start" -ForegroundColor Yellow
}
Write-Host ""

# Start backend
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🚀 Starting Backend (FastAPI)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   URL: http://localhost:8000" -ForegroundColor White
Write-Host "   Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""

$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    Set-Location backend
    
    # Activate virtual environment if it exists
    if (Test-Path "venv\Scripts\Activate.ps1") {
        & "venv\Scripts\Activate.ps1"
    }
    
    # Start FastAPI with uvicorn
    python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
}

Write-Host "✅ Backend starting (Job ID: $($backendJob.Id))" -ForegroundColor Green
Write-Host ""

# Wait a bit for backend to start
Write-Host "⏳ Waiting 5 seconds for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
Write-Host ""

# Start frontend
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🎨 Starting Frontend (React + Vite)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   URL: http://localhost:3000" -ForegroundColor White
Write-Host ""

$frontendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    Set-Location frontend
    
    # Start Vite dev server
    npm run dev
}

Write-Host "✅ Frontend starting (Job ID: $($frontendJob.Id))" -ForegroundColor Green
Write-Host ""

# Wait a bit for frontend to start
Write-Host "⏳ Waiting 5 seconds for frontend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
Write-Host ""

Write-Host "========================================" -ForegroundColor Green
Write-Host "✅ Both services started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Access Points:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "📊 Monitoring Logs:" -ForegroundColor Cyan
Write-Host "   Backend:  Receive-Job -Id $($backendJob.Id) -Keep" -ForegroundColor White
Write-Host "   Frontend: Receive-Job -Id $($frontendJob.Id) -Keep" -ForegroundColor White
Write-Host ""
Write-Host "🛑 To Stop Services:" -ForegroundColor Cyan
Write-Host "   Stop-Job -Id $($backendJob.Id); Stop-Job -Id $($frontendJob.Id)" -ForegroundColor White
Write-Host "   Remove-Job -Id $($backendJob.Id); Remove-Job -Id $($frontendJob.Id)" -ForegroundColor White
Write-Host ""
Write-Host "💡 Tip: Press Ctrl+C to exit this script (services will continue running)" -ForegroundColor Yellow
Write-Host ""

# Monitor both jobs
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "📡 Live Logs (Ctrl+C to stop monitoring)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

try {
    while ($true) {
        # Get backend output
        $backendOutput = Receive-Job -Id $backendJob.Id
        if ($backendOutput) {
            Write-Host "[BACKEND] " -ForegroundColor Blue -NoNewline
            Write-Host $backendOutput
        }
        
        # Get frontend output
        $frontendOutput = Receive-Job -Id $frontendJob.Id
        if ($frontendOutput) {
            Write-Host "[FRONTEND] " -ForegroundColor Magenta -NoNewline
            Write-Host $frontendOutput
        }
        
        # Check if jobs are still running
        if ($backendJob.State -ne "Running") {
            Write-Host "❌ Backend job stopped!" -ForegroundColor Red
            break
        }
        if ($frontendJob.State -ne "Running") {
            Write-Host "❌ Frontend job stopped!" -ForegroundColor Red
            break
        }
        
        Start-Sleep -Milliseconds 500
    }
}
finally {
    Write-Host ""
    Write-Host "🛑 Stopping services..." -ForegroundColor Yellow
    Stop-Job -Id $backendJob.Id -ErrorAction SilentlyContinue
    Stop-Job -Id $frontendJob.Id -ErrorAction SilentlyContinue
    Remove-Job -Id $backendJob.Id -ErrorAction SilentlyContinue
    Remove-Job -Id $frontendJob.Id -ErrorAction SilentlyContinue
    Write-Host "✅ Services stopped" -ForegroundColor Green
}

