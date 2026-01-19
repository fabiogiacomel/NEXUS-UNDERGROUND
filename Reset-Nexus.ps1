Write-Host "==========================================" -ForegroundColor Red
Write-Host "      NEXUS: EMERGENCY HARD RESET         " -ForegroundColor Red
Write-Host "==========================================" -ForegroundColor Red

# 1. Kill Processes
Write-Host "[*] Terminating lingering processes..." -ForegroundColor Yellow
Stop-Process -Name "python" -ErrorAction SilentlyContinue -Force
Stop-Process -Name "node" -ErrorAction SilentlyContinue -Force
Stop-Process -Name "uvicorn" -ErrorAction SilentlyContinue -Force

# 2. Clean State
Write-Host "[*] Wiping temporary database..." -ForegroundColor Yellow
if (Test-Path "backend/nexus.db") {
    Remove-Item "backend/nexus.db" -Force
}

# 3. Restart Backend
Write-Host "[*] Booting Nexus Core (Backend)..." -ForegroundColor Green
Start-Process python -ArgumentList "-m backend.main" -WindowStyle Minimized

# 4. Restart Frontend
Write-Host "[*] Booting Projector HUD (Frontend)..." -ForegroundColor Green
Set-Location "frontend"
Start-Process npm -ArgumentList "run dev" -WindowStyle Minimized
Set-Location ..

Write-Host ""
Write-Host "SYSTEM REBOOT SEQUENCE INITIATED." -ForegroundColor Cyan
Write-Host "Please wait 10 seconds for services to stabilize." -ForegroundColor Gray
Start-Sleep -Seconds 10

# 5. Verify
Write-Host ""
./Monitor-NexusStatus.ps1
