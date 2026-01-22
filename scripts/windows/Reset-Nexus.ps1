Write-Host "==========================================" -ForegroundColor Red
Write-Host "      NEXUS: DOCKER HARD RESET            " -ForegroundColor Red
Write-Host "==========================================" -ForegroundColor Red

# 1. Kill Containers and Volumes
Write-Host "[*] Terminating Docker Containers & Wiping Volumes..." -ForegroundColor Yellow
docker-compose down -v

# 2. Kill Lingering Local Processes (Just in case)
Write-Host "[*] Ensuring no local interference..." -ForegroundColor Yellow
Stop-Process -Name "python", "node", "uvicorn" -ErrorAction SilentlyContinue -Force

# 3. Restart
Write-Host "[*] Rebooting System..." -ForegroundColor Green
.\Start-NexusSystem.ps1
