"""
api/main.py  —  FastAPI inference service

Run locally:
    uvicorn api.main:app --reload --port 8000

Endpoints:
    GET  /health   → liveness check
    POST /predict  → returns predicted house price
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pickle
import os
import yaml
import numpy as np

from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(
    title="House Price Prediction API",
    description="Predicts King County house prices using a trained RandomForest model.",
    version="1.0.0",
)

# Initialize Prometheus Instrumentator
Instrumentator().instrument(app).expose(app)

# ── Load config and model at startup ─────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "config.yaml")

with open(CONFIG_PATH) as f:
    CONFIG = yaml.safe_load(f)

MODEL_PATH = CONFIG["artifacts"]["model_output_path"]

if not os.path.exists(MODEL_PATH):
    raise RuntimeError(
        f"Model file not found at '{MODEL_PATH}'. "
        "Run the Airflow pipeline first to train and save the model."
    )

with open(MODEL_PATH, "rb") as f:
    MODEL = pickle.load(f)

print(f"[API] Model loaded from {MODEL_PATH}")


# ── Request / Response schemas ────────────────────────────────────────────────

class HouseFeatures(BaseModel):
    bedrooms:      int
    bathrooms:     float
    sqft_living:   int
    sqft_lot:      int
    floors:        float
    waterfront:    int
    view:          int
    condition:     int
    grade:         int
    sqft_above:    int
    sqft_basement: int
    yr_built:      int
    zipcode:       int
    lat:           float
    long:          float
    sqft_living15: int
    sqft_lot15:    int
    was_renovated: int   # 1 if renovated, 0 if not (replaces yr_renovated)

    class Config:
        json_schema_extra = {
            "example": {
                "bedrooms": 3, "bathrooms": 2.0, "sqft_living": 1800,
                "sqft_lot": 5000, "floors": 1.0, "waterfront": 0,
                "view": 0, "condition": 3, "grade": 7, "sqft_above": 1800,
                "sqft_basement": 0, "yr_built": 1990, "zipcode": 98074,
                "lat": 47.6168, "long": -122.045,
                "sqft_living15": 1800, "sqft_lot15": 5000, "was_renovated": 0
            }
        }


class PredictionResponse(BaseModel):
    predicted_price_usd: float
    model_path: str


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": MODEL is not None}


@app.post("/predict", response_model=PredictionResponse)
def predict(features: HouseFeatures):
    try:
        input_array = np.array([[
            features.bedrooms, features.bathrooms, features.sqft_living,
            features.sqft_lot, features.floors, features.waterfront,
            features.view, features.condition, features.grade,
            features.sqft_above, features.sqft_basement, features.yr_built,
            features.zipcode, features.lat, features.long,
            features.sqft_living15, features.sqft_lot15, features.was_renovated,
        ]])

        price = float(MODEL.predict(input_array)[0])
        return PredictionResponse(
            predicted_price_usd=round(price, 2),
            model_path=MODEL_PATH,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
