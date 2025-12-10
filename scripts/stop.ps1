# HomeView AI - Stop All Services

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   HomeView AI - Stopping Services" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Function to kill process on a specific port
function Stop-ProcessOnPort {
    param (
        [int]$Port,
        [string]$ServiceName
    )
    
    Write-Host "🛑 Stopping $ServiceName (Port $Port)..." -ForegroundColor Yellow
    
    $connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    
    if ($connections) {
        foreach ($conn in $connections) {
            $process = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
            if ($process) {
                Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
                Write-Host "   ✅ Stopped $($process.Name) (PID: $($process.Id))" -ForegroundColor Green
            }
        }
    } else {
        Write-Host "   ℹ️  No process found on port $Port" -ForegroundColor Gray
    }
}

# Stop Backend (Port 8000)
Stop-ProcessOnPort -Port 8000 -ServiceName "Backend Server"

# Stop Frontend (Port 3000)
Stop-ProcessOnPort -Port 3000 -ServiceName "Frontend Server"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host " ✅ All services stopped" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

