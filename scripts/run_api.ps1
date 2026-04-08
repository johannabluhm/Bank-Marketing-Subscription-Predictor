# Executa a API FastAPI a partir da raiz do repositório.
# Se houver um ambiente virtual em .venv, ele usará o python desse ambiente.
$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

$venvPython = Join-Path $repoRoot '.venv\Scripts\python.exe'
if (Test-Path $venvPython) {
    $python = $venvPython
} else {
    $python = 'python'
}

$env:PYTHONPATH = '.'
& $python -m uvicorn app.main:app --reload --port 8000
