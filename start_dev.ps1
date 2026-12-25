# Starts both Django DRF backend (port 8000) and Vite React frontend (port 5173) locally on Windows.
$ErrorActionPreference = "Stop"

Write-Host "Starting HOD : Dr. Geeta Tripathi — JNTU R22 Exam & AI Quiz Portal..." -ForegroundColor Yellow

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $py)) {
    Write-Host "Creating .venv and installing backend requirements..." -ForegroundColor Cyan
    python -m venv (Join-Path $root ".venv")
    & $py -m pip install -r (Join-Path $root "requirements.txt")
}

Write-Host "Running migrations & ensuring seed data..." -ForegroundColor Cyan
& $py (Join-Path $root "backend\manage.py") migrate --noinput
& $py (Join-Path $root "backend\manage.py") seed_portal

Write-Host "Launching Django API on http://127.0.0.1:8000 ..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root'; & '$py' backend\manage.py runserver 127.0.0.1:8000"

Write-Host "Launching Vite React Frontend on http://localhost:5173 ..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; npm run dev"

Write-Host "Open http://localhost:5173 in your browser!" -ForegroundColor Yellow
