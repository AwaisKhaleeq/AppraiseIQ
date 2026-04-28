"""
ml_pipeline_dag.py  —  place this file inside ~/airflow/dags/

Pipeline order:
  load_data → preprocess → train_model → push_to_github
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# ── Make sure Airflow can find your src/ and config/ directories ──────────────
PROJECT_ROOT = "/home/hasan/MLops Project"   # ← change if your path differs
sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)
# ─────────────────────────────────────────────────────────────────────────────

default_args = {
    "owner": "hasan",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "start_date": datetime(2024, 1, 1),
}

dag = DAG(
    dag_id="house_price_ml_pipeline",
    default_args=default_args,
    description="End-to-end ML pipeline: load → preprocess → train → push",
    schedule="@weekly",   # or set to None for manual-only triggering
    catchup=False,
    tags=["mlops", "house-price"],
)


# ── Task functions ─────────────────────────────────────────────────────────────

def task_load_data(**context):
    from src.data_loader import load_config, load_data
    cfg = load_config()
    df  = load_data(cfg)
    # Push to XCom so the next task can pick up the shape (optional — useful for logs)
    context["ti"].xcom_push(key="row_count", value=len(df))
    print(f"[DAG] Data loaded: {len(df)} rows")


def task_preprocess(**context):
    from src.data_loader import load_config, load_data
    from src.preprocessor import preprocess
    cfg = load_config()
    df  = load_data(cfg)
    X_train, X_test, y_train, y_test, features = preprocess(df, cfg)
    context["ti"].xcom_push(key="feature_count", value=len(features))
    print(f"[DAG] Preprocessing done. Features: {features}")


def task_train_model(**context):
    from src.data_loader import load_config, load_data
    from src.preprocessor import preprocess
    from src.trainer import train_and_log
    cfg = load_config()
    df  = load_data(cfg)
    X_train, X_test, y_train, y_test, features = preprocess(df, cfg)
    model_path = train_and_log(X_train, X_test, y_train, y_test, features, cfg)
    context["ti"].xcom_push(key="model_path", value=model_path)
    print(f"[DAG] Training complete. Model at: {model_path}")


def task_push_to_github(**context):
    from src.data_loader import load_config
    from src.github_pusher import git_push
    cfg = load_config()
    git_push(cfg)
    print("[DAG] GitHub push complete.")


# ── Task definitions ───────────────────────────────────────────────────────────

t1_load = PythonOperator(
    task_id="load_data",
    python_callable=task_load_data,
    dag=dag,
)

t2_preprocess = PythonOperator(
    task_id="preprocess",
    python_callable=task_preprocess,
    dag=dag,
)

t3_train = PythonOperator(
    task_id="train_model",
    python_callable=task_train_model,
    dag=dag,
)

t4_push = PythonOperator(
    task_id="push_to_github",
    python_callable=task_push_to_github,
    dag=dag,
)

# ── Dependency chain ───────────────────────────────────────────────────────────
t1_load >> t2_preprocess >> t3_train >> t4_push
