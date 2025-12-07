# HomeView AI - Stop All Services
# Stops both backend and frontend processes

Write-Host "Stopping HomeView AI..." -ForegroundColor Cyan
Write-Host ""

# Stop all background jobs (backend)
$jobs = Get-Job | Where-Object { $_.State -eq 'Running' }

if ($jobs) {
    Write-Host "Stopping $($jobs.Count) background job(s)..." -ForegroundColor Yellow
    
    foreach ($job in $jobs) {
        Write-Host "  Stopping Job ID: $($job.Id)" -ForegroundColor Gray
        Stop-Job -Id $job.Id
        Remove-Job -Id $job.Id -Force
    }
    
    Write-Host "All jobs stopped" -ForegroundColor Green
} else {
    Write-Host "No running jobs found" -ForegroundColor Gray
}

# Also kill any remaining Python processes on port 8000
Write-Host ""
Write-Host "Checking for processes on port 8000..." -ForegroundColor Yellow

try {
    $process = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
    
    if ($process) {
        Write-Host "Stopping process on port 8000 (PID: $process)" -ForegroundColor Gray
        Stop-Process -Id $process -Force
        Write-Host "Process stopped" -ForegroundColor Green
    } else {
        Write-Host "No process running on port 8000" -ForegroundColor Gray
    }
} catch {
    Write-Host "Could not check port 8000 (may require admin)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "HomeView AI stopped" -ForegroundColor Green
