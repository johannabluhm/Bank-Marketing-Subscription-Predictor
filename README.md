# Bank Marketing — Resumo rápido

Este repositório contém um pipeline de treino e uma API para o dataset UCI
Bank Marketing. O objetivo é treinar um modelo (RandomForest) dentro de um
sklearn Pipeline (pré-processamento + classificador) e servir previsões via
FastAPI.

Arquivos importantes
- `bank_marketing_pro/app/` — API FastAPI, loader do modelo, esquemas e
  configuração
- `bank_marketing_pro/scripts/` — scripts de treinamento
- `bank_marketing_pro/models/` — local padrão onde o modelo e metadados são
  salvos
- `tests/` — suíte de testes (pytest)
- `doc.md` — documentação detalhada (em Português)

Comandos rápidos (PowerShell)

O jeito mais recomendado e automático de rodar todos os passos (setup, treino, testes e API) é executando:

```powershell
.\run_all.ps1
```

Caso prefira rodar passo a passo manualmente:

1) Criar e ativar venv

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Instalar dependências

```powershell
pip install -r bank_marketing_pro\requirements.txt
```

3) Treinar modelo (grava `bank_marketing_pro/models/`)

```powershell
python .\scripts\train_model.py
```

4) Rodar API (desenvolvimento)

```powershell
.\scripts\run_api.ps1
```

5) Testes

```powershell
python -m pytest -q
```

Docker (resumo)

- Há um exemplo de `Dockerfile` na `doc.md`. Para construir e executar:

```powershell
docker build -t bank-marketing:latest .
docker run --rm -p 8000:8000 bank-marketing:latest
```

Contribuição e CI

- O repositório inclui um workflow mínimo de GitHub Actions em
  `.github/workflows/ci.yml` que roda `ruff`, valida `black` e executa
  `pytest` em PRs/push para `main`.
- Consulte `doc.md` para instruções detalhadas, design e decisões.

