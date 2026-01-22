Write-Host "=== NEXUS PROTOCOL: SYSTEM INITIALIZATION ===" -ForegroundColor Cyan

# 1. Define Paths
$ProjectRoot = "$PSScriptRoot"
$VenvPath = "$ProjectRoot\.venv"
$PythonExe = "python.exe"

# 2. Check for Virtual Environment
if (Test-Path $VenvPath) {
    Write-Host "[NEXUS] Virtual Environment detected." -ForegroundColor Green
}
else {
    Write-Host "[NEXUS] Creating Virtual Environment (Neural Link)..." -ForegroundColor Yellow
    
    # Try to find the best Python (prefer 3.11 if available, else standard)
    $SpecificPython = "C:\Users\fabio\AppData\Local\Programs\Python\Python311\python.exe"
    if (Test-Path $SpecificPython) {
        & $SpecificPython -m venv $VenvPath
    }
    else {
        python -m venv $VenvPath
    }
    
    if (-not (Test-Path $VenvPath)) {
        Write-Host "CRITICAL ERROR: Failed to create venv." -ForegroundColor Red
        exit 1
    }
}

# 3. Activate & Install Dependencies
Write-Host "[NEXUS] Syncing Dependencies..." -ForegroundColor Yellow
$VenvPython = "$VenvPath\Scripts\python.exe"
$VenvPip = "$VenvPath\Scripts\pip.exe"

# Upgrade PIP
& $VenvPython -m pip install --upgrade pip | Out-Null

# Install Requirements
if (Test-Path "$ProjectRoot\backend\requirements.txt") {
    & $VenvPip install -r "$ProjectRoot\backend\requirements.txt"
}
else {
    Write-Host "WARNING: backend/requirements.txt not found!" -ForegroundColor Red
}

# 4. Launch Application (Optional)
Write-Host "[NEXUS] Setup Complete." -ForegroundColor Green
Write-Host "To run the backend, use: .\.venv\Scripts\python.exe -m backend.main"
