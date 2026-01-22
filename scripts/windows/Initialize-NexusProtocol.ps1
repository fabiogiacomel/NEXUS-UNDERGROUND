<#
.SYNOPSIS
    NEXUS PROTOCOL: INFRASTRUCTURE INITIALIZER (PATCHED v2.1)
    Este script provisiona o ambiente "Hive Master" no Notebook do SysAdmin.
    CORREÇÕES: Refresh de variáveis de ambiente e verificação de PATH.
#>

# --- CONFIGURAÇÃO VISUAL (HACKER AESTHETICS) ---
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

# --- FUNÇÃO CRÍTICA: REFRESH DE AMBIENTE ---
Function Refresh-EnvironmentVariables {
    Write-NexusLog "REFRESHING SHELL ENVIRONMENT..." "SYSTEM"
    foreach ($level in "Machine", "User") {
        [Environment]::GetEnvironmentVariables($level).GetEnumerator() | ForEach-Object {
            if ($_.Name -match 'Path') {
                $env:Path = $_.Value + ";" + $env:Path
            }
            else {
                [Environment]::SetEnvironmentVariable($_.Name, $_.Value)
            }
        }
    }
}

Write-NexusLog "INITIALIZING NEXUS UPLINK..." "SYSTEM"
Write-NexusLog "CHECKING PRIVILEGES..." "INFO"

if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-NexusLog "ACCESS DENIED. RUN AS ROOT (ADMINISTRATOR)." "ERROR"
    Break
}

# --- FASE 1: GERENCIADOR DE PACOTES (WINGET) ---
Write-NexusLog "DEPLOYING PACKAGE MANAGER AGENTS..." "INFO"

# Adicionado tratamento para não falhar se já estiver instalado
$packages = @(
    @{Id = "Python.Python.3.11"; Name = "Python 3.11" },
    @{Id = "OpenJS.NodeJS.LTS"; Name = "Node.js LTS" },
    @{Id = "Git.Git"; Name = "Git" },
    @{Id = "Docker.DockerDesktop"; Name = "Docker Desktop" },
    @{Id = "Kubernetes.kubectl"; Name = "Kubernetes CLI" },
    @{Id = "Ollama.Ollama"; Name = "Ollama AI Core" }
)

foreach ($pkg in $packages) {
    Write-NexusLog "CHECKING: $($pkg.Name)..." "INFO"
    try {
        # Adicionei --no-upgrade para evitar erros se já tiver a versão mais nova
        winget install -e --id $pkg.Id --accept-source-agreements --accept-package-agreements --silent --no-upgrade
        Write-NexusLog "STATUS OK: $($pkg.Name)." "INFO"
    }
    catch {
        Write-NexusLog "WARNING: Could not auto-install $($pkg.Name). Check manually." "WARN"
    }
}

# --- PONTO CRÍTICO: RECARREGAR O PATH ---
# Isso permite usar 'python' e 'ollama' logo após a instalação
Refresh-EnvironmentVariables

# --- FASE 2: CONFIGURAÇÃO DO CÉREBRO (OLLAMA) ---
Write-NexusLog "CONFIGURING AI NEURAL NETWORK..." "SYSTEM"

$envVar = "OLLAMA_HOST"
$envVal = "0.0.0.0"

if ([Environment]::GetEnvironmentVariable($envVar, "Machine") -ne $envVal) {
    Write-NexusLog "OPENING AI PORTS (0.0.0.0)..." "INFO"
    [Environment]::SetEnvironmentVariable($envVar, $envVal, "Machine")
    # Força atualização na sessão atual também
    $env:OLLAMA_HOST = "0.0.0.0"
}

Write-NexusLog "DOWNLOADING LLAMA 3.1 KNOWLEDGE BASE..." "INFO"
try {
    # Mata processos antigos do Ollama para garantir que a nova config de porta funcione
    Stop-Process -Name "ollama" -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    
    # Inicia o serviço em background
    Start-Process "ollama" "serve" -WindowStyle Hidden
    Write-NexusLog "WAITING FOR AI SERVICE TO BIND..." "INFO"
    Start-Sleep -Seconds 10 

    # Tenta o Pull
    ollama pull llama3.1
    Write-NexusLog "AI MODEL SYNCED." "INFO"
}
catch {
    Write-NexusLog "ERROR SYNCING AI. TRY MANUALLY: 'ollama pull llama3.1'" "ERROR"
    Write-NexusLog "DETAILS: $_" "ERROR"
}

# --- FASE 3: ESTRUTURA DO PROJETO (SCAFFOLDING) ---
Write-NexusLog "CONSTRUCTING FILESYSTEM..." "SYSTEM"

$ScriptDir = Split-Path $MyInvocation.MyCommand.Path
$BasePath = (Get-Item $ScriptDir).Parent.Parent.FullName
$Structure = @(
    "$BasePath\backend-core\app\modules",
    "$BasePath\frontend-uplink\src\components",
    "$BasePath\infrastructure\k8s-manifests",
    "$BasePath\infrastructure\docker-images"
)

foreach ($path in $Structure) {
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Force -Path $path | Out-Null
        Write-NexusLog "SECTOR CREATED: $path" "INFO"
    }
}

# --- FASE 4: PYTHON ENVIRONMENT ---
Write-NexusLog "INITIALIZING PYTHON VIRTUAL ENVIRONMENT..." "INFO"

# Verifica se o Python está acessível após o refresh
if (Get-Command "python" -ErrorAction SilentlyContinue) {
    Set-Location "$BasePath\backend-core"
    
    if (-not (Test-Path ".venv")) {
        try {
            python -m venv .venv
            Write-NexusLog "VENV DEPLOYED." "INFO"
        }
        catch {
            Write-NexusLog "PYTHON INSTALLED BUT VENV FAILED." "WARN"
        }
    }

    # Criar requirements.txt
    $reqContent = @"
fastapi
uvicorn[standard]
python-socketio
sqlalchemy
aiosqlite
pydantic
requests
httpx
kubernetes
"@
    Set-Content -Path "requirements.txt" -Value $reqContent
}
else {
    Write-NexusLog "CRITICAL: PYTHON NOT DETECTED IN PATH. RESTART TERMINAL AND RUN PHASE 4 MANUALLY." "ERROR"
}

# --- FASE 5: FINALIZAÇÃO ---
Write-NexusLog "--- SYSTEM READY ---" "SYSTEM"
Write-NexusLog "IMPORTANT NOTICES FOR OPERATOR:" "INFO"
Write-NexusLog "1. DOCKER DESKTOP: Requires a REBOOT and WSL2 installation." "WARN"
Write-NexusLog "2. IF DOCKER FAILS: Run 'wsl --install' in a new terminal." "WARN"
Write-NexusLog "3. ENVIRONMENT: Restart this terminal to ensure all tools work globally." "INFO"

Pause
