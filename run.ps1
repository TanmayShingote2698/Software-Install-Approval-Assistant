$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python was not found in PATH."
}

$backendCommand = "Set-Location '$projectRoot'; python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
$frontendCommand = "Set-Location '$projectRoot'; python -m streamlit run frontend/app.py --server.headless true --server.port 8501"

Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", $backendCommand -WorkingDirectory $projectRoot
Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", $frontendCommand -WorkingDirectory $projectRoot

$backendReady = $false
$frontendReady = $false

for ($attempt = 1; $attempt -le 30; $attempt++) {
    if (-not $backendReady) {
        try {
            $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
            $backendReady = $health.status -eq "healthy"
        } catch {}
    }

    if (-not $frontendReady) {
        try {
            $frontend = Invoke-WebRequest -Uri "http://127.0.0.1:8501" -TimeoutSec 2 -UseBasicParsing
            $frontendReady = $frontend.StatusCode -eq 200
        } catch {}
    }

    if ($backendReady -and $frontendReady) {
        break
    }

    Start-Sleep -Seconds 1
}

if (-not $backendReady) {
    throw "FastAPI did not become ready at http://127.0.0.1:8000."
}

if (-not $frontendReady) {
    throw "Streamlit did not become ready at http://127.0.0.1:8501."
}

Write-Host "FastAPI is running: http://127.0.0.1:8000"
Write-Host "API documentation: http://127.0.0.1:8000/docs"
Write-Host "Streamlit is running: http://localhost:8501"

Start-Process "http://localhost:8501"
