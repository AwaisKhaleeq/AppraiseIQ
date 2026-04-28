import pickle
import os
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np


def train_and_log(X_train, X_test, y_train, y_test, feature_names: list, config: dict) -> str:
    """
    Train a RandomForest model, log everything to MLflow,
    register the best model, and save a .pkl file.

    Returns: local path to the saved .pkl file
    """
    mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
    mlflow.set_experiment(config["mlflow"]["experiment_name"])

    model_params = config["model"]["params"]
    output_path = config["artifacts"]["model_output_path"]
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with mlflow.start_run() as run:
        # --- Train ---
        model = RandomForestRegressor(**model_params)
        model.fit(X_train, y_train)

        # --- Evaluate ---
        preds = model.predict(X_test)
        mae  = mean_absolute_error(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        r2   = r2_score(y_test, preds)

        print(f"[trainer] MAE={mae:.2f}  RMSE={rmse:.2f}  R2={r2:.4f}")

        # --- Log to MLflow ---
        mlflow.log_params(model_params)
        mlflow.log_metrics({"mae": mae, "rmse": rmse, "r2": r2})
        mlflow.log_param("features", feature_names)

        mlflow.sklearn.log_model(
            sk_model=model,
            artifact_path="model",
            registered_model_name=config["mlflow"]["model_name"],
        )

        # --- Save .pkl locally ---
        with open(output_path, "wb") as f:
            pickle.dump(model, f)

        print(f"[trainer] Model saved to {output_path}")
        print(f"[trainer] MLflow run_id: {run.info.run_id}")

    return output_path


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from src.data_loader import load_config, load_data
    from src.preprocessor import preprocess

    cfg = load_config()
    df  = load_data(cfg)
    X_train, X_test, y_train, y_test, feat = preprocess(df, cfg)
    train_and_log(X_train, X_test, y_train, y_test, feat, cfg)
