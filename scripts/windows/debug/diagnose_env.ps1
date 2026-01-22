Write-Host "=== PYTHON DIAGNOSTIC START ===" -ForegroundColor Cyan

# 1. Check Python Executables
Write-Host "`n[1] Checking 'where.exe python':" -ForegroundColor Yellow
try {
    $pyPaths = where.exe python
    $pyPaths
} catch {
    Write-Host "Python not found in PATH via where.exe" -ForegroundColor Red
}

# 2. Check Environment Variables
Write-Host "`n[2] Checking Environment Variables:" -ForegroundColor Yellow
Write-Host "PATH length: $($env:PATH.Length)"
$paths = $env:PATH -split ';'
$pyEnvPaths = $paths | Where-Object { $_ -match "Python" -or $_ -match "Scripts" }
if ($pyEnvPaths) {
    Write-Host "Found Python-related paths in PATH:"
    $pyEnvPaths | ForEach-Object { Write-Host "  - $_" }
} else {
    Write-Host "No explicit 'Python' paths found in PATH variable." -ForegroundColor Red
}

Write-Host "PYTHONPATH: $env:PYTHONPATH"
Write-Host "PYTHONHOME: $env:PYTHONHOME"

# 3. Check Active Python Version & PIP
Write-Host "`n[3] Active Python Version:" -ForegroundColor Yellow
python --version
python -c "import sys; print('Executable:', sys.executable); print('Sys Path:', sys.path)"

Write-Host "`n[4] PINIA / Frontend Check (Bonus):" -ForegroundColor Yellow
if (Test-Path "frontend/node_modules/pinia") {
    Write-Host "✅ frontend/node_modules/pinia EXISTS." -ForegroundColor Green
} else {
    Write-Host "❌ frontend/node_modules/pinia NOT FOUND." -ForegroundColor Red
}

Write-Host "`n=== DIAGNOSTIC END ===" -ForegroundColor Cyan
