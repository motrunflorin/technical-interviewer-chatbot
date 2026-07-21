$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

$ServerHost = "127.0.0.1"
$ServerPort = 8000

Write-Host ""
Write-Host "======================================"
Write-Host " Technical Interviewer"
Write-Host "======================================"
Write-Host ""

########################################
# Virtual environment
########################################

if (-not (Test-Path ".venv")) {
    Write-Host "[ERROR] Run .\scripts\create_env_windows.ps1 first."
    exit 1
}

$WindowsActivate = ".\.venv\Scripts\Activate.ps1"
$UnixActivate = ".\.venv\bin\Activate.ps1"

if (Test-Path $WindowsActivate) {
    . $WindowsActivate
}
elseif (Test-Path $UnixActivate) {
    . $UnixActivate
}
else {
    Write-Host "[ERROR] Could not activate the virtual environment."
    exit 1
}

########################################
# Models from config.py
########################################

$ChatModel = python -c `
    "from app.core.config import OLLAMA_CHAT_MODEL; print(OLLAMA_CHAT_MODEL)"

$EmbeddingModel = python -c `
    "from app.core.config import OLLAMA_EMBEDDING_MODEL; print(OLLAMA_EMBEDDING_MODEL)"

$VisionModel = python -c `
    "from app.core.config import OLLAMA_VISION_MODEL; print(OLLAMA_VISION_MODEL)"

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Could not read model names from app/core/config.py."
    exit 1
}

########################################
# Ollama
########################################

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] Ollama is not installed or is not available in PATH."
    exit 1
}

$OllamaReady = $false

try {
    Invoke-RestMethod `
        -Uri "http://127.0.0.1:11434/api/tags" `
        -Method Get `
        -TimeoutSec 3 | Out-Null

    $OllamaReady = $true
}
catch {
    Write-Host "[ollama] Starting Ollama..."

    Start-Process `
        -FilePath "ollama" `
        -ArgumentList "serve" `
        -WindowStyle Hidden `
        -RedirectStandardOutput ".ollama.log" `
        -RedirectStandardError ".ollama-error.log"

    for ($attempt = 1; $attempt -le 30; $attempt++) {
        Start-Sleep -Seconds 1

        try {
            Invoke-RestMethod `
                -Uri "http://127.0.0.1:11434/api/tags" `
                -Method Get `
                -TimeoutSec 3 | Out-Null

            $OllamaReady = $true
            break
        }
        catch {
            # Continue waiting.
        }
    }
}

if (-not $OllamaReady) {
    Write-Host "[ERROR] Ollama did not start."
    Write-Host "Check .ollama.log and .ollama-error.log."
    exit 1
}

function Ensure-Model {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Model
    )

    $InstalledModels = @(
        ollama list |
            Select-Object -Skip 1 |
            ForEach-Object {
                $Columns = $_ -split "\s+"

                if ($Columns.Count -gt 0) {
                    $Columns[0]
                }
            }
    )

    if ($InstalledModels -contains $Model) {
        Write-Host "[ollama] $Model already installed."
        return
    }

    Write-Host "[ollama] Pulling $Model..."
    ollama pull $Model

    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] Could not pull Ollama model: $Model"
        exit 1
    }
}

Ensure-Model -Model $ChatModel
Ensure-Model -Model $EmbeddingModel
Ensure-Model -Model $VisionModel

########################################
# Project folders
########################################

@(
    ".cache",
    "uploads",
    "logs",
    "generated_documents"
) | ForEach-Object {
    New-Item `
        -ItemType Directory `
        -Path $_ `
        -Force | Out-Null
}

########################################
# Knowledge reindex
########################################

Write-Host ""
Write-Host "[knowledge] Incremental reindex..."

python main.py reindex

if ($LASTEXITCODE -ne 0) {
    Write-Host "[warning] Reindex failed."
    Write-Host "[warning] Chat will start without semantic retrieval."
}

########################################
# Stop anything already using the port
########################################

function Stop-PortProcess {
    param(
        [Parameter(Mandatory = $true)]
        [int]$Port
    )

    Write-Host ""
    Write-Host "[server] Checking port $Port..."

    $Connections = @(
        Get-NetTCPConnection `
            -LocalPort $Port `
            -State Listen `
            -ErrorAction SilentlyContinue
    )

    $ProcessIds = @(
        $Connections |
            Select-Object -ExpandProperty OwningProcess -Unique
    )

    if ($ProcessIds.Count -eq 0) {
        Write-Host "[server] Port $Port is already free."
        return
    }

    foreach ($ProcessId in $ProcessIds) {
        Write-Host (
            "[server] Stopping process {0} on port {1}..." `
                -f $ProcessId, $Port
        )

        Stop-Process `
            -Id $ProcessId `
            -Force `
            -ErrorAction SilentlyContinue
    }

    for ($attempt = 1; $attempt -le 10; $attempt++) {
        Start-Sleep -Milliseconds 500

        $StillUsed = Get-NetTCPConnection `
            -LocalPort $Port `
            -State Listen `
            -ErrorAction SilentlyContinue

        if (-not $StillUsed) {
            Write-Host "[server] Port $Port is free."
            return
        }
    }

    Write-Host "[ERROR] Port $Port is still in use."
    exit 1
}

Stop-PortProcess -Port $ServerPort

########################################
# Open browser
########################################

Start-Job -ScriptBlock {
    param(
        [string]$HostName,
        [int]$PortNumber
    )

    Start-Sleep -Seconds 2
    Start-Process "http://${HostName}:${PortNumber}"
} -ArgumentList $ServerHost, $ServerPort | Out-Null

########################################
# Start application
########################################

Write-Host ""
Write-Host "Server running at http://${ServerHost}:${ServerPort}"
Write-Host "Press CTRL+C to stop."
Write-Host ""

python main.py serve `
    --host $ServerHost `
    --port $ServerPort