Write-Host "=== NEXUS CORE: BOOT SEQUENCE ===" -ForegroundColor Cyan
$ProjectRoot = "$PSScriptRoot"
$VenvUvicorn = "$ProjectRoot\.venv\Scripts\uvicorn.exe"

if (-not (Test-Path $VenvUvicorn)) {
    Write-Host "CRITICAL: Virtual Environment or Uvicorn not found. Running setup..." -ForegroundColor Yellow
    powershell -ExecutionPolicy Bypass -File "$ProjectRoot\setup_nexus.ps1"
}

Write-Host "initializing backend uplink..." -ForegroundColor Green
# Running uvicorn with reload enabled
& $VenvUvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
