import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np


def preprocess(df: pd.DataFrame, config: dict):
    """
    Clean and split the house price dataset.

    Returns: X_train, X_test, y_train, y_test, feature_names
    """
    target = config["data"]["target_column"]
    drop_cols = config["data"].get("drop_columns", [])

    # Drop non-feature columns
    df = df.drop(columns=[c for c in drop_cols if c in df.columns], errors="ignore")

    # Parse yr_renovated: 0 means never renovated, treat as binary flag
    if "yr_renovated" in df.columns:
        df["was_renovated"] = (df["yr_renovated"] > 0).astype(int)
        df = df.drop(columns=["yr_renovated"])

    # Drop any remaining nulls
    df = df.dropna()

    X = df.drop(columns=[target])
    y = df[target]

    test_size = config["preprocessing"]["test_size"]
    random_state = config["preprocessing"]["random_state"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    print(f"[preprocessor] Train: {len(X_train)} rows | Test: {len(X_test)} rows")
    return X_train, X_test, y_train, y_test, list(X.columns)
