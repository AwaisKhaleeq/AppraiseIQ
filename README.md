<div align="center">

# 🏠 AppraiseIQ

### Real-time property valuations with a self-retraining, self-monitoring AI pipeline

**~14 ms per estimate · R² 0.84 · one-command deployment**

`FastAPI` · `scikit-learn` · `MLflow` · `Airflow` · `Docker` · `GitHub Actions` · `AWS EC2` · `Prometheus` · `Grafana`

</div>

---

**AppraiseIQ** is an automated valuation model (AVM) delivered as a production-ready service. Send it a property's features and it returns an estimated market price in milliseconds. You can call it from a listing portal, a mortgage pre-qualification flow, a CRM or an investment dashboard.

The model is only part of the product. Around it, AppraiseIQ handles the whole **machine-learning lifecycle**:

- **Retraining:** Apache Airflow retrains the model every week.
- **Versioning:** every training run is tracked and registered in MLflow.
- **Delivery:** GitHub Actions builds a Docker image, publishes it to Docker Hub and deploys it to AWS EC2 on every push, with no manual steps.
- **Monitoring:** Prometheus and Grafana track request traffic and response time in real time.

The reference deployment is trained on 21,613 home sales from King County, WA (Seattle area). Nothing in the pipeline is specific to that region: point it at another market's sales data and it retrains for that market.

---

## 🎯 Who it's for

| Customer | How they use AppraiseIQ |
|---|---|
| **Real-estate portals and brokers** | Show an instant "estimated value" on every listing, and flag listings priced far above or below the estimate |
| **Mortgage lenders and banks** | Pre-qualify borrowers in seconds and screen collateral before ordering a full appraisal |
| **Property investors and funds** | Revalue whole portfolios in one batch call (about 75K properties per second) |
| **Insurers** | Estimate rebuild and replacement values when quoting |
| **PropTech startups** | Add a valuation engine through a REST API without building an ML team |

---

## 📌 At a glance

| | |
|---|---|
| **Problem** | Estimate the sale price of a residential property from 18 structural and location features |
| **Model** | `RandomForestRegressor` (100 trees, `max_depth=10`, scikit-learn) |
| **Accuracy** | **R² = 0.838**, **MAE ≈ $79.8K**, **MAPE ≈ 14.6%** on a held-out test set |
| **vs. baseline** | **37% lower MAE** than linear regression ($127.5K → $79.8K) |
| **Latency** | **~5 ms** model inference (p50), **~14 ms** end-to-end `POST /predict` (p50) |
| **Throughput** | ~75,000 rows/s batch scoring on one machine |
| **Artifact size** | 8.3 MB (`models/house_price_model.pkl`) |
| **Serving** | FastAPI + Uvicorn in Docker, on AWS EC2 |
| **Orchestration** | Apache Airflow (weekly retraining DAG) |
| **Tracking / Registry** | MLflow |
| **CI/CD** | GitHub Actions → Docker Hub → EC2 (zero manual steps) |
| **Monitoring** | Prometheus (5 s scrape) + auto-provisioned Grafana dashboard |

---

## 💡 Why AppraiseIQ matters

**Business value**

- **Instant valuations.** A pricing estimate comes back in milliseconds instead of waiting days for a manual appraisal. This suits listing tools, mortgage pre-qualification, portfolio revaluation and lead scoring.
- **Accurate enough for triage.** 77% of predictions land within ±20% of the actual sale price, and about half within ±10%. That is good enough to flag over- or under-priced listings and to prioritise human review.
- **Cheap to run.** An 8 MB model on a single small EC2 instance, with no GPU, serves thousands of predictions per minute.
- **Stays fresh.** The weekly Airflow DAG retrains on the latest data, so the model can follow market drift without anyone remembering to rerun a notebook.

**Engineering value (what makes it MLOps, not just ML)**

| Concern | How it's handled |
|---|---|
| Reproducibility | All hyperparameters, split ratio and seed live in `config/config.yaml`. Retraining yields the same model. |
| Experiment tracking | Every run logs params, metrics (MAE / RMSE / R²), feature list and the model to **MLflow** |
| Model registry | Each run registers a new version of `house_price_model` in the MLflow Model Registry |
| Automation | **Airflow** DAG: `load_data → preprocess → train_model → push_to_github` on a `@weekly` schedule |
| Continuous delivery | Push to `main` → **GitHub Actions** builds the image and tags it `:latest` + `:<commit-sha>` (immutable, rollback-friendly) |
| Continuous deployment | The same workflow SSHes into **EC2** and runs `deploy.sh` (pull → `compose down` → `compose up -d` → prune) |
| Observability | `prometheus-fastapi-instrumentator` exposes `/metrics`. **Grafana** charts request rate and latency out of the box. |
| Portability | Everything ships as containers via `docker-compose.yml` |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Training["Training (Airflow, weekly)"]
        A[load_data] --> B[preprocess] --> C[train_model] --> D[push_to_github]
        C -- params, metrics, model --> M[(MLflow<br/>Tracking + Registry)]
    end

    D -- new .pkl + api --> G[GitHub repo]
    G -- push to main --> CI[GitHub Actions]
    CI -- build & push<br/>:latest / :sha --> DH[(Docker Hub)]
    CI -- scp + ssh deploy.sh --> EC2

    subgraph EC2["AWS EC2 (docker compose)"]
        API[FastAPI ml-api :8000] -- /metrics --> P[Prometheus :9090]
        P --> GF[Grafana :3000]
    end
    DH -- docker pull --> API
    U[Client] -- POST /predict --> API
```

---

## 🤖 Model details

**Dataset:** [King County House Sales](https://www.kaggle.com/datasets/harlfoxem/housesalesprediction), with 21,613 homes sold between May 2014 and May 2015. The median sale price is $450,000.

**Preprocessing** (`src/preprocessor.py`)
- Drop `id` and `date`
- Turn `yr_renovated` into a binary `was_renovated` flag (raw years are mostly `0`)
- Drop rows with nulls
- 80/20 train/test split (`random_state=42`): 17,290 training rows and 4,323 test rows

**Features (18):** `bedrooms, bathrooms, sqft_living, sqft_lot, floors, waterfront, view, condition, grade, sqft_above, sqft_basement, yr_built, zipcode, lat, long, sqft_living15, sqft_lot15, was_renovated`

**Hyperparameters** (`config/config.yaml`): `n_estimators=100`, `max_depth=10`, `random_state=42`

### 📊 Evaluation (held-out test set, n = 4,323)

| Model | MAE | RMSE | R² | MAPE |
|---|---:|---:|---:|---:|
| Linear Regression (baseline) | $127,497 | $212,544 | 0.701 | 24.96% |
| **Random Forest (deployed)** | **$79,786** | **$156,587** | **0.838** | **14.56%** |

| Error band | Share of test predictions |
|---|---:|
| within ±10% of true price | 49.3% |
| within ±20% of true price | 77.2% |

**What drives the price** (Random Forest feature importance):

| Feature | Importance |
|---|---:|
| `grade` (construction quality, 1–13) | 0.337 |
| `sqft_living` | 0.290 |
| `lat` | 0.155 |
| `long` | 0.059 |
| `waterfront` | 0.034 |
| `yr_built` | 0.029 |

Quality, size and location explain about 84% of the model's decisions. This matches the usual real-estate rule of thumb: *location, size, condition*.

### ⚡ Latency & performance

Measured on an 8-core laptop CPU (Python 3.11, scikit-learn 1.5), after a warm-up:

| Measurement | p50 | p95 | p99 |
|---|---:|---:|---:|
| Model inference, single row | 5.0 ms | 7.7 ms | 11.3 ms |
| End-to-end `POST /predict` (FastAPI, JSON validation + inference) | 13.5 ms | 19.1 ms | 30.6 ms |

- **Batch scoring:** 4,323 rows in 58 ms, about **75K rows/s**
- **Training time:** about 9 s on the full training set
- **Cold start:** the model is loaded once at API startup, so requests never pay the deserialisation cost

The live p50/p95 latency on EC2 shows up in the Grafana panel **"⏱️ Prediction Latency"**.

> These numbers come from retraining the pipeline with the exact config in this repo on the public dataset. The reproduced model is essentially the same size as the committed `house_price_model.pkl` (8,325,317 bytes vs 8,325,351 bytes).

---

## 📁 Repository layout

```
AppraiseIQ/
├── .github/workflows/docker-build-push.yml   # CI/CD: build → push → deploy to EC2
├── docker-compose.yml                         # ml-api + Prometheus + Grafana
├── deploy.sh                                  # run on EC2: pull, restart, prune
├── monitoring/
│   ├── prometheus.yml                         # scrapes ml-api:8000 every 5s
│   ├── datasources/datasource_config.yml      # Grafana → Prometheus datasource
│   └── dashboards/                            # auto-provisioned Grafana dashboard
├── MLops Project/                             # ← Docker build context
│   ├── Dockerfile                             # python:3.11-slim + uvicorn
│   ├── api/main.py                            # FastAPI service (+ Prometheus metrics)
│   ├── config/config.yaml                     # single source of truth for the pipeline
│   ├── dags/ml_pipeline_dag.py                # Airflow DAG
│   ├── src/
│   │   ├── data_loader.py
│   │   ├── preprocessor.py
│   │   ├── trainer.py                         # trains + logs to MLflow + saves .pkl
│   │   └── github_pusher.py                   # commits & pushes new model
│   ├── models/house_price_model.pkl
│   ├── requirements.txt                       # full pipeline (Airflow, MLflow, …)
│   └── requirements-api.txt                   # slim serving deps
├── api/main.py, models/, requirements.txt     # top-level copies for local runs
```

---

## 🚀 Getting started

### 1. Run the full stack locally (API + monitoring)

```bash
git clone https://github.com/AwaisKhaleeq/AppraiseIQ.git
cd AppraiseIQ
docker compose up -d
```

| Service | URL |
|---|---|
| API docs (Swagger) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Prometheus metrics | http://localhost:8000/metrics |
| Prometheus | http://localhost:9090 |
| Grafana (`admin` / `admin`) | http://localhost:3000 |

### 2. Make a prediction

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
        "bedrooms": 3, "bathrooms": 2.0, "sqft_living": 1800, "sqft_lot": 5000,
        "floors": 1.0, "waterfront": 0, "view": 0, "condition": 3, "grade": 7,
        "sqft_above": 1800, "sqft_basement": 0, "yr_built": 1990, "zipcode": 98074,
        "lat": 47.6168, "long": -122.045, "sqft_living15": 1800, "sqft_lot15": 5000,
        "was_renovated": 0
      }'
```

```json
{ "predicted_price_usd": 498919.08, "model_path": "models/house_price_model.pkl" }
```

### 3. Retrain the model

```bash
cd "MLops Project"
pip install -r requirements.txt

# 1) put the Kaggle CSV at the path set in config/config.yaml → data.path
# 2) start MLflow
mlflow server --host 0.0.0.0 --port 5000
# 3a) one-off training run
python -m src.trainer
# 3b) or schedule it: copy dags/ml_pipeline_dag.py into ~/airflow/dags/
#     and set PROJECT_ROOT in that file
```

Open http://localhost:5000 to compare runs and model versions in MLflow.

### 4. CI/CD setup (GitHub secrets)

| Secret | Purpose |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub account |
| `DOCKERHUB_TOKEN` | Docker Hub access token |
| `EC2_HOST` | Public IP / DNS of the EC2 instance |
| `EC2_SSH_KEY` | Private key for the `ubuntu` user |

The EC2 instance needs Docker and Docker Compose installed, and inbound ports **8000, 9090 and 3000** open in its security group.

---

## 🔌 API reference

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Liveness check: `{"status": "ok", "model_loaded": true}` |
| `POST` | `/predict` | Returns `predicted_price_usd` for one property |
| `GET` | `/metrics` | Prometheus metrics (request count, latency histograms, …) |
| `GET` | `/docs` | Interactive Swagger UI |

Pydantic validates the request schema, so a malformed request gets a `422` before it reaches the model.

---

## ⚠️ Limitations & roadmap

- **Data recency.** Training data covers 2014–2015, so absolute prices are below today's market. The retraining DAG is in place, but it needs a fresh data source.
- **Heavy-tailed error.** RMSE is about twice MAE, which means luxury and waterfront homes produce the largest misses. Next steps: log-transform the target and try gradient boosting (LightGBM / XGBoost).
- **Hard-coded paths.** `config.yaml` and the DAG contain absolute paths (`/home/hasan/...`) that must be edited per machine. Plan: move them to environment variables.
- **Model loading.** The API loads a pickled file baked into the image. Plan: load `models:/house_price_model/Production` from the MLflow registry instead, and add a `model_version` field to responses.
- **Monitoring depth.** Dashboards currently cover traffic and latency. Next: prediction-distribution and data-drift panels (for example, Evidently), and alerting rules.
- **Testing.** Add unit tests for preprocessing and an API smoke test as a CI gate before the image is pushed.

---

## 🧰 Tech stack

`Python 3.11` · `scikit-learn` · `pandas` · `NumPy` · `FastAPI` · `Uvicorn` · `Pydantic` · `MLflow` · `Apache Airflow` · `Docker` · `Docker Compose` · `GitHub Actions` · `Docker Hub` · `AWS EC2` · `Prometheus` · `Grafana`

---

<div align="center"><sub><b>AppraiseIQ</b>: instant, accurate, always up-to-date property valuations.</sub></div>
