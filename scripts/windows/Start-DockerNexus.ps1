Write-Host "=== NEXUS DOCKER LAUNCHER ===" -ForegroundColor Cyan

# 1. Check Docker
if (-not (Get-Command "docker" -ErrorAction SilentlyContinue)) {
    Write-Host "CRITICAL: Docker not found. Please install Docker Desktop." -ForegroundColor Red
    exit 1
}

# 2. Build and Launch
Write-Host "[*] Building and Starting Containers..." -ForegroundColor Yellow
# --build ensures we pick up changes in Dockerfiles/requirements
docker-compose up --build -d

# 3. Monitor
Write-Host "[*] Stack Deployed. Following Logs..." -ForegroundColor Green
docker-compose logs -f
