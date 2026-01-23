# NEXUS CONSOLE v1.0
# "The Operator's Interface"

$ScriptDir = Split-Path $MyInvocation.MyCommand.Path
$RootDir = (Get-Item $ScriptDir).Parent.Parent.FullName

function Draw-Header {
    Clear-Host
    Write-Host "==================================================" -ForegroundColor Green
    Write-Host "     N E X U S   U N D E R G R O U N D" -ForegroundColor Green
    Write-Host "         O P E R A T O R   C O N S O L E" -ForegroundColor DarkGreen
    Write-Host "==================================================" -ForegroundColor Green
    Write-Host ""
}

function Wait-Key {
    Write-Host "`nPress any key to continue..." -ForegroundColor DarkGray
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

function Run-Script {
    param($ScriptName)
    $Path = Join-Path $ScriptDir $ScriptName
    if (Test-Path $Path) {
        Write-Host "`n>>> EXECUTING $ScriptName...`n" -ForegroundColor Cyan
        & $Path
    }
    else {
        Write-Host "`n[ERROR] Script not found: $ScriptName" -ForegroundColor Red
    }
    Wait-Key
}

function Run-Debug-Script {
    param($ScriptName)
    $Path = Join-Path $ScriptDir "debug" $ScriptName
    if (Test-Path $Path) {
        Write-Host "`n>>> EXECUTING DEBUG: $ScriptName...`n" -ForegroundColor Yellow
        & $Path
    }
    else {
        Write-Host "`n[ERROR] Debug Script not found: $ScriptName" -ForegroundColor Red
    }
    Wait-Key
}

function Show-Docker-Status {
    Write-Host "`n>>> DOCKER STATUS CHECK...`n" -ForegroundColor Cyan
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    Wait-Key
}

function Show-Ollama-Status {
    Write-Host "`n>>> AI BRAIN STATUS (OLLAMA)...`n" -ForegroundColor Cyan
    
    # Check Container Status
    $status = docker inspect -f '{{.State.Status}}' nexus_ollama 2>$null
    
    if ($status -eq "running") {
        Write-Host "CONTAINER: ONLINE (nexus_ollama)" -ForegroundColor Green
        Write-Host "Checking API (via Localhost:11434)..."
        try {
            $resp = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 3
            Write-Host "API: RESPONDING" -ForegroundColor Green
            Write-Host "MODELS AVAILABLE:"
            if ($resp.models) {
                $resp.models | ForEach-Object { Write-Host " - $($_.name)" -ForegroundColor Yellow }
            }
            else {
                Write-Host " - [NONE] (Pull a model with 'docker exec nexus_ollama ollama pull llama3.1')" -ForegroundColor Red
            }
        }
        catch {
            Write-Host "API: NOT RESPONDING ($($_.Exception.Message))" -ForegroundColor Red
        }
    }
    else {
        if ([string]::IsNullOrWhiteSpace($status)) {
            Write-Host "CONTAINER: NOT FOUND (Run 'Start Nexus System')" -ForegroundColor Red
        }
        else {
            Write-Host "CONTAINER: $status" -ForegroundColor Yellow
        }
    }
    Wait-Key
}

# --- MAIN LOOP ---
do {
    Draw-Header
    Write-Host " 1. [SYSTEM]  Start Nexus System (Full Stack)"
    Write-Host " 2. [SYSTEM]  Stop Nexus System"
    Write-Host " 3. [SYSTEM]  Restart Nexus System"
    Write-Host ""
    Write-Host " 4. [STATUS]  Monitor System Status"
    Write-Host " 5. [STATUS]  View Docker Containers"
    Write-Host ""
    Write-Host " 6. [AI]      Check Ollama (AI Brain)"
    Write-Host " 7. [AI]      Restart AI Service (Docker)"
    Write-Host ""
    Write-Host " 8. [DEBUG]   Run Diagnostics Tool"
    Write-Host " 9. [DEBUG]   Reset Database & State"
    Write-Host ""
    Write-Host " 0. [EXIT]    Disconnect"
    Write-Host ""
    Write-Host "==================================================" -ForegroundColor Green
    
    $sel = Read-Host " COMMAND > "

    switch ($sel) {
        "1" { Run-Script "Start-NexusSystem.ps1" }
        "2" { Run-Script "Stop-NexusSystem.ps1" }
        "3" { Run-Script "Reboot-NexusSystem.ps1" }
        "4" { Run-Script "Monitor-NexusStatus.ps1" }
        "5" { Show-Docker-Status }
        "6" { Show-Ollama-Status }
        "7" { 
            Write-Host "Restarting Ollama Container..."
            docker restart nexus_ollama
            Wait-Key 
        }
        "8" { Run-Debug-Script "diagnose_env.ps1" }
        "9" { Run-Script "Reset-Nexus.ps1" }
        "0" { Write-Host "Closing Link..." -ForegroundColor DarkGray; break }
        default { Write-Host "Invalid Command." -ForegroundColor Red; Start-Sleep -Milliseconds 500 }
    }
} while ($true)
