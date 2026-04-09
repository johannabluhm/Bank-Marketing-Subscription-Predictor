 # Modelo Bank Marketing — Arquitetura e Design

Este documento descreve a arquitetura, decisões de design e como executar
os componentes de treinamento e serviço (serving) do projeto do modelo
Bank Marketing.

## Visão geral

 - Adicionar um job de CI que construa e faça smoke test da imagem é útil
   para validar o runtime.
   - `models/` — artefato do modelo salvo e metadados (gerados pelo treino)
 - `tests/` — suíte de testes com pytest

 Fluxo:
 1. Treinamento: `scripts/train_bank_marketing.py` baixa o dataset Bank
    Marketing (tenta `ucimlrepo` e, se não disponível, faz fallback para o
    arquivo do UCI), pré-processa os atributos usando um `ColumnTransformer`
    (StandardScaler para numéricos e OneHotEncoder para categóricos), treina
    um `RandomForestClassifier` dentro de um `Pipeline` do scikit-learn e
    salva o pipeline treinado com `joblib` e um JSON de metadados em
    `bank_marketing_pro/models/`.
 2. Serviço (serving): `app/main.py` expõe uma aplicação FastAPI com os
    endpoints `/health`, `/info` e `/predict`. A aplicação usa o `lifespan`
    do FastAPI para carregar o modelo uma vez no startup através de um
    carregador singleton (thread-safe) em `app/model.py`.
    O endpoint `/health` retorna o status de carregamento e a versão do
    modelo (`model_version`) extraída dos metadados salvos. O endpoint
    `/predict` inclui uma seção `metadata` leve com `model_version`
    e `sklearn_version`.

 ## Decisões de design

 - Algoritmo: `RandomForestClassifier`
   - Escolhido por robustez, interpretabilidade e por não exigir grande
     sensibilidade ao escalonamento de features. É uma boa escolha para
     datasets tabulares e adequada para demonstração.

 - Pré-processamento no `Pipeline`
   - O pré-processamento (codificação + escalonamento) está embutido no
     `Pipeline` do scikit-learn para garantir comportamento idêntico entre
     treino e serviço e evitar duplicação de lógica.

 - Validação: Pydantic v2
   - Os esquemas de entrada usam `ConfigDict(extra="forbid")` para rejeitar
     campos desconhecidos (HTTP 422) e `Annotated` + `Field(ge/le)` / `Literal`
     para restrições numéricas e categóricas, permitindo validação rigorosa.

 - Carregamento do modelo: singleton + lifespan
   - O carregador implementa um padrão singleton thread-safe acionado no
     startup do FastAPI (`lifespan`), garantindo que o modelo seja carregado
     apenas uma vez. Caso o artefato não esteja presente, os endpoints
     retornam HTTP 503.

 ## Executando localmente

A forma mais rápida de executar todo o pipeline (criar ambiente, instalar dependências, treinar modelo, rodar testes e subir a API) é através do script unificado na raiz do repositório:

```powershell
.\run_all.ps1
```

### Execução manual (passo a passo)

1. Criar e ativar um ambiente virtual (PowerShell):

 ```powershell
 python -m venv .venv
 .\.venv\Scripts\Activate.ps1
 ```

 2. Instalar dependências:

 ```powershell
 pip install -r bank_marketing_pro\requirements.txt
 ```

 3. Treinar o modelo (salva artefato em `bank_marketing_pro/models`):

 ```powershell
 python .\scripts\train_model.py
 ```

 4. Executar a API:

 ```powershell
 & ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --port 8000
 ```

 5. Endpoints disponíveis: `/predict` (POST), `/health` (GET), `/info` (GET).
    O endpoint `/health` expõe `model_version`, e `/predict` retorna
    `metadata` leve com `model_version` e `sklearn_version`.
    A documentação interativa está em `http://127.0.0.1:8000/docs`.

 ## Testes

 - Os testes unitários e de integração ficam em `tests/` e podem ser executados
   com:

 ```powershell
 python -m pytest tests/ -v
 ```

 - Use `scripts/run_tests.ps1` para interromper um servidor de desenvolvimento
   (uvicorn) caso esteja em execução e rodar o pytest sem que o reloader
   interfira.

 ## Docker

 ### Exemplo: Dockerfile multi-stage

 Abaixo segue um exemplo mínimo e recomendado de `Dockerfile` multi-stage
 que pode ser inserido na raiz do repositório. Ele instala dependências,
 copia o código e (opcionalmente) permite treinar dentro da imagem ou copiar
 um artefato pré-treinado.

 ```dockerfile
 # Build stage
 FROM python:3.11-slim as build
 WORKDIR /app
 COPY bank_marketing_pro/requirements.txt ./
 RUN python -m pip install --upgrade pip \
     && pip install --no-cache-dir -r bank_marketing_pro/requirements.txt

 # Copia o código fonte (e opcionalmente treina o modelo nesta etapa)
 COPY . /app

 # Runtime stage
 FROM python:3.11-slim
 WORKDIR /app
 ENV PYTHONUNBUFFERED=1

 # Instala apenas dependências de runtime
 COPY --from=build /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

 # Copia o código da aplicação e o modelo pré-treinado
 COPY bank_marketing_pro /app/bank_marketing_pro

 EXPOSE 8000
 CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
 ```

 Observações:
 - Se desejar imagens menores, considere usar `distroless` ou estratégias de
   redução de dependências; treinar durante o build aumenta o tamanho da
   imagem e o tempo de build. Para builds reprodutíveis, é comum treinar
   fora da imagem e copiar o artefato.

 ### Build & execução local (PowerShell)

 Para construir a imagem (executar na raiz do repositório):

 ```powershell
 docker build -t bank-marketing:latest .
 ```

 Para executar o container:

 ```powershell
 docker run --rm -p 8000:8000 bank-marketing:latest
 ```

 Verificar `/health`:

 ```powershell
 Invoke-RestMethod -Uri http://127.0.0.1:8000/health
 ```

 ## CI: o que o workflow incluído faz

 - O repositório inclui um workflow mínimo em `.github/workflows/ci.yml` que:
   - Instala dependências a partir de `bank_marketing_pro/requirements.txt`.
   - Executa `ruff` para checar lint.
   - Executa `black --check` para validar formatação.
   - Executa a suíte de testes com `pytest`.

 Se desejar que a CI também construa a imagem Docker e faça um teste rápido
 (smoke test) contra `/health`, posso adicionar um job que:

 1. Constrói a imagem Docker no runner do Actions.
 2. Inicia o container em background.
 3. Executa um teste simples contra `http://localhost:8000/health`.
 4. Encerra o container.

 Esse padrão é comum para validar a imagem runtime; me diga se quer que eu
 adicione isso e se também devo configurar push para um registro (GHCR ou
 Docker Hub).

 ## Observações e trabalhos futuros

 - Adicionar CI (GitHub Actions) para rodar testes e linters em PRs (já existe
   um workflow básico, mas posso expandir).
 - Considerar ajuste de hiperparâmetros (GridSearchCV) e versionamento do
   modelo para produção.
    && pip install --no-cache-dir -r bank_marketing_pro/requirements.txt

# Copy source and (optionally) run training here if you want the container to
# produce the model artifact during image build. For reproducible builds it's
# common to run training beforehand and COPY the artifact into the image.
COPY . /app

# Runtime stage
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1

# Install only runtime deps
COPY --from=build /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# Copy app source and the pre-trained model (if you built it outside)
COPY bank_marketing_pro /app/bank_marketing_pro

# Expose port and run uvicorn
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Notes:
- If you prefer smaller images, consider `python:3.11-slim` -> `gcr.io/distroless/python3` or use `pip install --target` to control files included.
- Building the model during image build increases image size and build time. For CI it's often preferable to run training outside the image and COPY the artifact into the runtime image.

### Build & run locally (PowerShell)

Build the image (run at repo root):

```powershell
docker build -t bank-marketing:latest .
```

Run the container:

```powershell
docker run --rm -p 8000:8000 bank-marketing:latest
```

Verify `/health`:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/health
```

### CI: what the included GitHub Actions workflow does

- The repository includes a minimal workflow at `.github/workflows/ci.yml` that:
  - Installs dependencies from `bank_marketing_pro/requirements.txt`.
  - Runs `ruff` to check for lint issues.
  - Runs `black --check` to ensure formatting is consistent.
  - Runs the test suite via `pytest`.

If you'd like CI to also build the Docker image and run a quick smoke test
(`curl`/`Invoke-RestMethod` to `/health`), I can add a job that:
1. Builds the Docker image (on the Actions runner).
2. Starts the container in the background.
3. Runs a smoke-check against `http://localhost:8000/health`.
4. Tears down the container.

This is a common CI pattern to validate the runtime image; tell me if you want
that added and whether to push images to a registry (GitHub Container Registry or Docker Hub).

## Notes and future work

- Add CI (GitHub Actions) to run tests & linters on PRs.
- Consider hyperparameter tuning (GridSearchCV) and model versioning for
  production readiness.
