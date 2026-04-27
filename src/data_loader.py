import pandas as pd
import yaml
import os


def load_config(config_path: str = "config/config.yaml") -> dict:
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def load_data(config: dict) -> pd.DataFrame:
    """Load the raw CSV from the path defined in config."""
    data_path = config["data"]["path"]

    if not os.path.exists(data_path):
        raise FileNotFoundError(
            f"Dataset not found at '{data_path}'. "
            "Make sure your CSV is in the Data/ folder."
        )

    df = pd.read_csv(data_path)
    print(f"[data_loader] Loaded {len(df)} rows, {len(df.columns)} columns.")
    return df


if __name__ == "__main__":
    cfg = load_config()
    df = load_data(cfg)
    print(df.head())
