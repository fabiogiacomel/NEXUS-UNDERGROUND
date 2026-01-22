function Show-Status {
    param (
        [string]$Name,
        [int]$Port,
        [string]$ProcessName
    )

    $status = "OFFLINE"
    $color = "Red"
    
    # Check TCP Port
    $tcp = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    if ($tcp -and $tcp.State -eq 'Listen') {
        $status = "ONLINE"
        $color = "Green"
    }

    Write-Host -NoNewline "$Name".PadRight(20)
    Write-Host -NoNewline "["
    Write-Host -NoNewline $status -ForegroundColor $color
    Write-Host "]"
}

Clear-Host
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   NEXUS UNDERGROUND: SYSTEM MONITOR      " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Backend (FastAPI)
Show-Status -Name "NEXUS CORE (API)" -Port 8000

# 2. Frontend (Undertow) with fallback check
$fe_status = "OFFLINE"
$fe_color = "Red"
$tcp_fe = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue
if (-not $tcp_fe) { $tcp_fe = Get-NetTCPConnection -LocalPort 5174 -ErrorAction SilentlyContinue }

if ($tcp_fe -and $tcp_fe.State -eq 'Listen') {
    $fe_status = "ONLINE"
    $fe_color = "Green"
}
Write-Host -NoNewline "PROJECTOR (HUD)".PadRight(20)
Write-Host -NoNewline "["
Write-Host -NoNewline $fe_status -ForegroundColor $fe_color
Write-Host "]"

# 3. AI Engine (Ollama)
Show-Status -Name "AI BRAIN (OLLAMA)" -Port 11434

# 4. Database Check (File Existence)
$dbMsg = "MISSING"
$dbColor = "Red"
if (Test-Path "nexus.db") {
    $dbMsg = "FOUND"
    $dbColor = "Green"
}
Write-Host -NoNewline "DATABASE (SQL)".PadRight(20)
Write-Host -NoNewline "["
Write-Host -NoNewline $dbMsg -ForegroundColor $dbColor
Write-Host "]"

# 5. K8s Check (Optional)
Write-Host -NoNewline "THE HIVE (K8S)".PadRight(20)
try {
    $nodes = kubectl get nodes 2>$null
    if ($nodes) {
        Write-Host "[" -NoNewline
        Write-Host "CONNECTED" -ForegroundColor Green -NoNewline
        Write-Host "]"
    }
    else {
        Write-Host "[" -NoNewline
        Write-Host "DISCONNECTED" -ForegroundColor Yellow -NoNewline
        Write-Host "]"
    }
}
catch {
    Write-Host "[" -NoNewline
    Write-Host "NOT INSTALLED" -ForegroundColor DarkGray -NoNewline
    Write-Host "]"
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "SYSTEM DIAGNOSTIC COMPLETE."
Write-Host "==========================================" -ForegroundColor Cyan
