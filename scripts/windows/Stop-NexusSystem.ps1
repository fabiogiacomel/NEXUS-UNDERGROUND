<#
.SYNOPSIS
    NEXUS PROTOCOL: SYSTEM SHUTDOWN
    Encerra todos os processos relacionados ao Nexus (Backend, Frontend, AI).
    PRESERVA O BANCO DE DADOS.
#>

$Host.UI.RawUI.BackgroundColor = "Black"
$Host.UI.RawUI.ForegroundColor = "Red"
Clear-Host

Function Write-NexusLog {
    param([string]$Message, [string]$Type = "INFO")
    $Color = "Green"
    if ($Type -eq "SHUTDOWN") { $Color = "Red" }
    if ($Type -eq "WARN") { $Color = "Yellow" }
    
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] [$Type] :: $Message" -ForegroundColor $Color
}

Write-NexusLog "INITIATING SYSTEM SHUTDOWN..." "SHUTDOWN"

# 1. LISTA DE ALVOS
$Targets = @("python", "node", "uvicorn", "ollama", "ollama_app_sentinel")

# 2. EXECUTAR KILL
foreach ($process in $Targets) {
    if (Get-Process $process -ErrorAction SilentlyContinue) {
        Write-NexusLog "TERMINATING: $process" "SHUTDOWN"
        Stop-Process -Name $process -Force -ErrorAction SilentlyContinue
    }
    else {
        Write-NexusLog "ALREADY OFFLINE: $process" "WARN"
    }
}

# 3. CLEANUP (TEMPORÁRIOS APENAS)
Write-NexusLog "CLEANING CACHE..." "WARN"
$ScriptDir = Split-Path $MyInvocation.MyCommand.Path
$RootPath = (Get-Item $ScriptDir).Parent.Parent.FullName

# Remove __pycache__ recursivamente
Get-ChildItem -Path $RootPath -Recurse -Filter "__pycache__" -Directory -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Write-NexusLog "SYSTEM IS NOW OFFLINE." "SHUTDOWN"
Start-Sleep -Seconds 2
