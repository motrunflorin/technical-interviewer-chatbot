$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

Write-Host ""
Write-Host "======================================"
Write-Host " Technical Interviewer - Environment"
Write-Host "======================================"
Write-Host ""

if (-not (Test-Path ".venv")) {
    Write-Host "[setup] Creating virtual environment..."
    py -m venv .venv
}

& ".\.venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
New-Item -ItemType Directory -Force .cache, uploads, logs, generated_documents | Out-Null
Write-Host "Environment ready. Start with .\scripts\run_windows.ps1"
