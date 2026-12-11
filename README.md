<p align="center">
  <img src="assets/logo.svg" alt="Lake House Bitcoin" width="720">
</p>

<p align="center">
  Pipeline de dados em camadas (bronze, silver e gold) que coleta o histórico diário do Bitcoin, treina um modelo de regressão e serve as previsões por uma API FastAPI protegida.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.143-009688?logo=fastapi&logoColor=white">
  <img alt="Uvicorn" src="https://img.shields.io/badge/Uvicorn-0.54-2094F3">
  <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic-2.14-E92063?logo=pydantic&logoColor=white">
  <img alt="Celery" src="https://img.shields.io/badge/Celery-5.6-37814A?logo=celery&logoColor=white">
  <img alt="Redis" src="https://img.shields.io/badge/Redis-8.1-DC382D?logo=redis&logoColor=white">
  <img alt="Pandas" src="https://img.shields.io/badge/Pandas-3.0-150458?logo=pandas&logoColor=white">
  <img alt="Apache Arrow" src="https://img.shields.io/badge/PyArrow-23.0-3EC6B0?logo=apachearrow&logoColor=white">
  <img alt="Apache Parquet" src="https://img.shields.io/badge/Apache_Parquet-storage-50ABF1?logo=apache&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-1.8-F7931A?logo=scikitlearn&logoColor=white">
  <img alt="Joblib" src="https://img.shields.io/badge/Joblib-1.5-6A737D">
  <img alt="Requests" src="https://img.shields.io/badge/Requests-2.34-3776AB">
  <img alt="Binance API" src="https://img.shields.io/badge/Binance_API-klines-F0B90B?logo=binance&logoColor=black">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/GitHub_Actions-CI-2088FF?logo=githubactions&logoColor=white">
</p>

---

## Sobre o projeto

O **Lake House Bitcoin** coleta candles diários do par BTCUSDT na API pública da Binance, trata os dados em três camadas inspiradas na Medallion Architecture, treina um `HistGradientBoostingRegressor` para prever o fechamento do dia seguinte e expõe tudo por uma API autenticada com rate limit.

Um worker Celery executa o pipeline e o retreino a cada 12 horas (configurável), e o Redis atua como broker, backend de resultados e contador do rate limit.

## Principais recursos

- Ingestão dos últimos 1000 candles diários de BTCUSDT, com 3 tentativas em caso de erro HTTP.
- Camadas **bronze** (JSON), **silver** (Parquet tipado e limpo) e **gold** (Parquet com `before_close` e `target`).
- Modelo `HistGradientBoostingRegressor`, com split temporal 80/20 e faixa de acerto ajustada automaticamente.
- Persistência atômica do modelo e da configuração, sem arquivo pela metade.
- Previsão sob demanda a partir do último candle fechado.
- Autenticação por `Bearer token` e rate limit por IP e global, ambos no Redis.
- Agendamento com Celery Beat e `chain` de tarefas (`pipeline` seguido de `retrain`).
- Execução conteinerizada com Docker Compose e CI no GitHub Actions.

## Arquitetura

```mermaid
flowchart LR
    Client["Cliente"] -->|"Bearer token"| MW["Middleware<br/>auth + rate limit"]
    MW --> API["FastAPI"]
    MW <-->|"contadores"| Redis[("Redis")]

    API --> Predict["/predict"]
    API --> Pipeline["/pipeline"]
    API --> Health["/health"]

    Beat["Celery Beat"] -->|"a cada 12h"| Redis
    Redis --> Worker["Celery Worker"]

    Worker --> ETL["ETL"]
    Pipeline --> ETL
    Binance["API Binance<br/>BTCUSDT 1d"] --> ETL

    ETL --> Bronze["Bronze<br/>JSON"]
    Bronze --> Silver["Silver<br/>Parquet"]
    Silver --> Gold["Gold<br/>Parquet"]
    Gold --> Train["Treino<br/>HistGradientBoosting"]
    Train --> Model[("joblib + config.json")]
    Model --> Predict
```

### Camadas de dados

| Camada | Formato | Conteúdo |
|---|---|---|
| Bronze | JSON | Resposta original da Binance. |
| Silver | Parquet | Colunas nomeadas, valores convertidos para `float`, arredondados e sem nulos. |
| Gold | Parquet | Silver com as colunas `before_close` (fechamento anterior) e `target` (fechamento seguinte). |

Os arquivos ficam em `data/storage/` e o modelo em `data/model/` (`joblib` e `config.json`).

## Estrutura do projeto

```text
LAKE_HOUSE_BITCOIN/
├── assets/
│   └── logo.svg
├── data/
│   ├── model/              # joblib + config.json
│   └── storage/            # bronze, silver e gold
├── script/
│   ├── background/         # Celery: connect, tasks e schedule
│   ├── db/                 # Cliente Redis assíncrono
│   ├── etl/                # bronze, silver, gold e manage
│   ├── model/              # train, test, retrain e inference
│   ├── server/             # FastAPI: main, middleware e handles
│   ├── config.py           # Leitura de variáveis de ambiente
│   ├── exceptions.py
│   └── logs.py
├── tests/
├── Dockerfile.api
├── Dockerfile.worker
├── Dockerfile.beat
├── compose.yaml
└── requirements.txt
```

## Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| Python 3.14 | Linguagem principal. |
| FastAPI | Rotas HTTP e validação. |
| Uvicorn | Servidor ASGI da API. |
| Pydantic | Schema das features do modelo. |
| Celery | Tarefas assíncronas e agendamento com Beat. |
| Redis | Broker e backend do Celery, rate limit da API. |
| Pandas | Transformações das camadas silver e gold. |
| PyArrow / Apache Parquet | Armazenamento colunar das camadas tratadas. |
| scikit-learn | `HistGradientBoostingRegressor` para a previsão. |
| Joblib | Serialização do modelo treinado. |
| Requests | Coleta dos candles na Binance. |
| python-dotenv | Carregamento do `.env`. |
| WatchGuardian | Logs da aplicação. |
| Docker e Docker Compose | Orquestração de API, worker, beat e Redis. |
| GitHub Actions | Testes e subida do ambiente no CI. |

## Configuração

Crie um arquivo `.env` na raiz do projeto:

```env
API_KEY=troque-esta-chave
REDIS_HOST=redis
```

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `API_KEY` | Sim | — | Token esperado no header `Authorization`. A API não sobe sem ela. |
| `REDIS_HOST` | Não | `localhost` | Host do Redis. No Compose use `redis`. |
| `REDIS_PORT` | Não | `6379` | Porta do Redis. |
| `REDIS_PASSWORD` | Não | — | Senha do Redis. |
| `RATE_LIMIT` | Não | `100` | Limite de requisições por IP. |
| `GLOBAL_RATE_LIMIT` | Não | `10000` | Limite global de requisições. |
| `SCHEDULE` | Não | a cada 12h | Agenda da task `daily`. |

> Nunca versione chaves reais. Use valores de teste apenas em desenvolvimento e CI.

## Como executar

### Com Docker

```bash
docker compose up --build
```

A API fica disponível em `http://localhost:8000`.

> O `/predict` só funciona depois que existir um modelo treinado. Gere os dados e o modelo executando a task `daily` no worker, ou use a rota `PATCH /pipeline/`.

### Localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Com o Redis rodando, abra três terminais:

```bash
# API
python -m uvicorn script.server.main:app --host 0.0.0.0 --port 8000 --reload

# Worker
python -m celery -A script.background.connect:app worker --loglevel=info

# Agendador
python -m celery -A script.background.connect:app beat --loglevel=info
```

## Rotas

Todas as rotas exigem o header `Authorization: Bearer <API_KEY>`. Sem ele, a API responde `401`. Ao exceder o rate limit, responde `429`.

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/health/` | Verifica se a API está de pé. Retorna `{"status": true}`. |
| `GET` | `/predict/` | Retorna a configuração do modelo: `features`, `threshold`, `range`, `retry` e `acerts`. |
| `POST` | `/predict/` | Busca o último candle fechado na Binance e devolve a previsão com as features usadas. |
| `POST` | `/pipeline/?layer=gold` | Retorna os dados de uma camada: `bronze`, `silver` ou `gold`. |
| `PATCH` | `/pipeline/` | Executa o pipeline completo e retorna os dados atualizados. |

### Exemplos

```bash
curl -H "Authorization: Bearer $API_KEY" http://localhost:8000/health/
curl -H "Authorization: Bearer $API_KEY" http://localhost:8000/predict/
curl -X POST -H "Authorization: Bearer $API_KEY" http://localhost:8000/predict/
```

Resposta de `POST /predict/`:

```json
{
  "predict": 94419.5,
  "features": {
    "open_time": 1735689600000.0,
    "open": 93425.1,
    "high": 94910.2,
    "low": 92700.0,
    "close": 94419.5,
    "volume": 18234.5,
    "close_time": 1735775999999.0,
    "before_close": 93420.3
  }
}
```

## Tarefas Celery

| Task | Descrição |
|---|---|
| `pipeline` | Coleta os dados e atualiza as camadas bronze, silver e gold. |
| `retrain` | Retreina o modelo com treino e teste juntos e salva `joblib` e `config.json`. |
| `daily` | Encadeia `pipeline` e `retrain`. Roda a cada 12 horas por padrão. |

## Modelo

- **Algoritmo:** `HistGradientBoostingRegressor` (`learning_rate=0.1`, `max_iter=200`, `max_depth=3`, `max_leaf_nodes=8`, `min_samples_leaf=50`).
- **Alvo:** preço de fechamento do dia seguinte (`target`).
- **Split:** 80% treino e 20% teste, em ordem temporal.
- **Faixa de acerto:** começa em 1% e sobe 1 ponto percentual até que pelo menos 40% das previsões de teste caiam dentro da faixa. O valor final é salvo em `config.json`.

## Testes e CI

```bash
python -m tests.bronze
python -m tests.silver
python -m tests.gold
python -m tests.manage_data
python -m tests.manage_data_silver
python -m tests.redis
python -m tests.api     # exige a API em execução e API_KEY definida
```

O workflow em `.github/workflows/app.yaml` roda em push e pull request nas branches `main` e `develop`: sobe um Redis, instala as dependências, executa os testes, cria um `.env` de teste, sobe o Docker Compose e testa a API.

## Próximas melhorias

- [ ] Compartilhar `data/` entre API e worker com volume bem definido.
- [ ] Gerar o primeiro modelo automaticamente ao subir o ambiente.
- [ ] Mover o treino para fora da requisição HTTP.
- [ ] Alinhar a versão do Python entre CI (3.11) e container (3.14).
- [ ] Métricas e monitoramento do worker.

---

<p align="center">
  Construído com Python, FastAPI, Celery, Redis e scikit-learn.
</p>
