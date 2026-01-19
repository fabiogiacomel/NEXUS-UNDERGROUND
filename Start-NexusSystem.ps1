<#
.SYNOPSIS
    NEXUS PROTOCOL: SYSTEM LAUNCHER
    Inicia Docker, Ollama, Backend e Frontend em um ambiente unificado (Windows Terminal).
#>

$Host.UI.RawUI.BackgroundColor = "Black"
$Host.UI.RawUI.ForegroundColor = "Green"
Clear-Host

Function Write-NexusLog {
    param([string]$Message, [string]$Type = "INFO")
    $Color = "Green"
    if ($Type -eq "ERROR") { $Color = "Red" }
    if ($Type -eq "WARN") { $Color = "Yellow" }
    if ($Type -eq "SYSTEM") { $Color = "Cyan" }
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] [$Type] :: $Message" -ForegroundColor $Color
}

Write-NexusLog "INITIATING SYSTEM LAUNCH SEQUENCE..." "SYSTEM"

# 1. VERIFICAR DOCKER
Write-NexusLog "CHECKING DOCKER ENGINE..." "INFO"
if (-not (Get-Process "Docker Desktop" -ErrorAction SilentlyContinue)) {
    Write-NexusLog "DOCKER IS OFFLINE. STARTING..." "WARN"
    $dockerPath = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dockerPath) {
        Start-Process $dockerPath
        Write-NexusLog "DOCKER START SIGNAL SENT. WAITING 15s..." "INFO"
        Start-Sleep -Seconds 15
    }
    else {
        Write-NexusLog "DOCKER EXECUTABLE NOT FOUND AT DEFAULT PATH." "ERROR"
    }
}
else {
    Write-NexusLog "DOCKER IS ONLINE." "INFO"
}

# 2. CONFIGURAR OLLAMA (ENVIRONMENT)
Write-NexusLog "CONFIGURING AI NETWORK..." "INFO"
$env:OLLAMA_HOST = "0.0.0.0"

# 3. PREPARAR CAMINHOS
$RootPath = "C:\Users\fabio\Documents\NexusUndergroud" # Ajuste se necessário para C:\Nexus-Underground
$BackendPath = "$RootPath\backend"
$FrontendPath = "$RootPath\frontend"

# Comandos para cada painel
$CmdOllama = "echo 'STARTING OLLAMA...'; `$env:OLLAMA_HOST='0.0.0.0'; ollama serve"
$CmdBackend = "echo 'STARTING BACKEND...'; cd '$RootPath'; & '.\venv\Scripts\python.exe' -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
$CmdFrontend = "echo 'STARTING FRONTEND...'; cd '$FrontendPath'; npm run dev"

# 4. LANÇAR WINDOWS TERMINAL (WT)
if ($false) {
    # Disabled WT for debugging/robustness
    Write-NexusLog "LAUNCHING UNIFIED COMMAND INTERFACE..." "SYSTEM"
    
    # Estrutura:
    # Tab 1: Monitor (Monitor-NexusStatus.ps1)
    # Split Pane: Backend
    # Split Pane: Frontend
    # Split Pane: Ollama
    
    $WtArgs = "-w 0 new-tab -p 'Windows PowerShell' -d '$RootPath' --title 'NEXUS MONITOR' powershell -NoExit -Command '.\Monitor-NexusStatus.ps1; echo `nMONITORING ACTIVE...'"
    $WtArgs += " `; split-pane -V -p 'Windows PowerShell' -s 0.6 -d '$BackendPath' --title 'BACKEND CORE' powershell -NoExit -Command `"$CmdBackend`""
    $WtArgs += " `; split-pane -H -p 'Windows PowerShell' -d '$FrontendPath' --title 'FRONTEND UPLINK' powershell -NoExit -Command `"$CmdFrontend`""
    $WtArgs += " `; split-pane -H -p 'Windows PowerShell' -d '$RootPath' --title 'AI CORE' powershell -NoExit -Command `"$CmdOllama`""
    
    Start-Process wt -ArgumentList $WtArgs
}
else {
    Write-NexusLog "WINDOWS TERMINAL NOT FOUND. LAUNCHING SEPARATE WINDOWS..." "WARN"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "$CmdOllama"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "$CmdBackend"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "$CmdFrontend"
}

Write-NexusLog "LAUNCH SEQUENCE COMPLETE." "SYSTEM"
