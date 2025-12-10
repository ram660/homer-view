# PowerShell wrapper for migrate.py
# Makes it easier to run migrations on Windows

param(
    [Parameter(Position=0)]
    [string]$Command = "help",
    
    [Parameter(Position=1)]
    [string]$Arg = ""
)

$ErrorActionPreference = "Stop"

# Activate virtual environment if it exists
$venvPath = Join-Path $PSScriptRoot "venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    Write-Host "Activating virtual environment..." -ForegroundColor Cyan
    & $venvPath
}

# Run the migration script
$migratePath = Join-Path $PSScriptRoot "migrate.py"

if ($Arg) {
    python $migratePath $Command $Arg
} else {
    python $migratePath $Command
}

exit $LASTEXITCODE

