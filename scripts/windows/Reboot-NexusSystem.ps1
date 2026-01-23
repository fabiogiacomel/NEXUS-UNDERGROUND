<#
.SYNOPSIS
    NEXUS PROTOCOL: SYSTEM REBOOT
    Orquestra o ciclo de vida do sistema: Shutdown -> Wait -> Start.
#>

$Host.UI.RawUI.BackgroundColor = "Black"
$Host.UI.RawUI.ForegroundColor = "Cyan"
Clear-Host

Write-Host "==========================================" -ForegroundColor Magenta
Write-Host "      NEXUS: CYCLING POWER SYSTEM         " -ForegroundColor Magenta
Write-Host "==========================================" -ForegroundColor Magenta
Write-Host ""

# 1. STOP
Write-Host "[*] CALLING STOP PROTOCOL..." -ForegroundColor Yellow
& "$PSScriptRoot\Stop-NexusSystem.ps1"

# 2. WAIT
Write-Host ""
Write-Host "[*] COOLING DOWN (5s)..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

$ErrorActionPreference = "Continue" # Ensure script continues on non-fatal errors

# 3. START
Write-Host ""
Write-Host "[*] INITIATING START SEQUENCER..." -ForegroundColor Green
try {
    & "$PSScriptRoot\Start-NexusSystem.ps1"
}
catch {
    Write-Host "[!] ERROR STARTING SYSTEM: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "    Details: $_" -ForegroundColor DarkRed
    Pause
}
