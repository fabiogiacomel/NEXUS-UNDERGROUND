Write-Host "=== NEXUS DOCKER SYSTEM LAUNCHER ===" -ForegroundColor Cyan
$ErrorActionPreference = "Continue"

# Function to check if Docker Daemon is ready
function Test-DockerDaemon {
    $dockerInfo = docker info 2>&1
    return $LastExitCode -eq 0
}

# 1. Check & Start Docker
Write-Host "[*] Checking Docker Status..." -ForegroundColor Cyan

if (-not (Test-DockerDaemon)) {
    Write-Host "[!] Docker Daemon is offline." -ForegroundColor Yellow
    $dockerPath = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    
    if (Test-Path $dockerPath) {
        Write-Host "[*] Attempting to start Docker Desktop..." -ForegroundColor Cyan
        Start-Process -FilePath $dockerPath
        
        Write-Host "[*] Waiting for Docker to initialize (this may take a minute)..." -ForegroundColor Cyan
        $retries = 60
        while ($retries -gt 0) {
            Write-Host -NoNewline "."
            Start-Sleep -Seconds 2
            if (Test-DockerDaemon) {
                Write-Host "`n[+] Docker is ONLINE." -ForegroundColor Green
                break
            }
            $retries--
        }
        
        if ($retries -eq 0) {
            Write-Host "`n[!] Timeout waiting for Docker. Please start it manually." -ForegroundColor Red
            exit 1
        }
    }
    else {
        Write-Host "CRITICAL: Docker Desktop not found at $dockerPath. Please start it manually." -ForegroundColor Red
        exit 1
    }
}
else {
    Write-Host "[+] Docker is ONLINE." -ForegroundColor Green
}

# 2. Build and Launch
Write-Host "[*] Initializing Nexus Stack..." -ForegroundColor Yellow
# --build ensures we pick up changes in Dockerfiles/requirements
docker-compose up --build -d

# 3. Validation with Retry
Write-Host "[*] Validating Services (Polling availability)..." -ForegroundColor Yellow

function Test-Service($url, $name) {
    for ($i = 1; $i -le 30; $i++) {
        try {
            $resp = Invoke-WebRequest -Uri $url -Method Get -ErrorAction Stop
            if ($resp.StatusCode -eq 200) {
                Write-Host "[+] ${name}: ONLINE" -ForegroundColor Green
                return $true
            }
        }
        catch {
            # Ignore connection errors while waiting
        }
        Write-Host -NoNewline "."
        Start-Sleep -Seconds 2
    }
    Write-Host "`n[-] ${name}: UNREACHABLE after timeout." -ForegroundColor Red
    return $false
}

Test-Service "http://localhost:5173" "Frontend" | Out-Null
Test-Service "http://localhost:8000/status" "Backend" | Out-Null

# 4. Monitor
Write-Host "`n[*] Stack Deployed. Tailing logs (Ctrl+C to exit logs, container keeps running)..." -ForegroundColor Green
docker-compose logs -f
