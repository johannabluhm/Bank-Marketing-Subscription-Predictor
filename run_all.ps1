# Executa o passo a passo completo do projeto Bank Marketing
$ErrorActionPreference = 'Stop'

$repoRoot = $PSScriptRoot
Set-Location $repoRoot
$env:PYTHONPATH = $repoRoot

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "1. Preparando o Ambiente Virtual (.venv)" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
if (-Not (Test-Path ".\.venv")) {
    Write-Host "Criando ambiente virtual..."
    python -m venv .venv
} else {
    Write-Host "Ambiente virtual ja existe."
}

$venvPython = Join-Path $repoRoot '.venv\Scripts\python.exe'

Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host "2. Instalando Dependencias" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r bank_marketing_pro\requirements.txt

Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host "3. Treinando o Modelo" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
& $venvPython .\scripts\train_model.py

Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host "4. Executando os Testes" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
& $venvPython -m pytest -q

Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host "5. Iniciando a API FastAPI" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "A API ficara em execucao. Acesse http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "Pressione Ctrl+C para encerrar." -ForegroundColor Yellow
.\scripts\run_api.ps1
