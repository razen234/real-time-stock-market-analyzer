import os
import pickle
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from config import SEQ_LEN

SCALER_DIR = os.path.join(os.path.dirname(__file__), "saved_scalers")
os.makedirs(SCALER_DIR, exist_ok=True)

FEATURES = [
    "open_price", "high_price", "low_price",
    "close_price", "volume", "sentiment_score"
]
TARGET = "close_price"


def get_scaler_path(ticker: str) -> str:
    return os.path.join(SCALER_DIR, f"scaler_{ticker}.pkl")


def save_scaler(scaler: MinMaxScaler, ticker: str):
    with open(get_scaler_path(ticker), "wb") as f:
        pickle.dump(scaler, f)
    print(f"  Scaler saved → saved_scalers/scaler_{ticker}.pkl")


def load_scaler(ticker: str) -> MinMaxScaler:
    path = get_scaler_path(ticker)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"No scaler found for '{ticker}'. "
            f"Run trainer.py first."
        )
    with open(path, "rb") as f:
        return pickle.load(f)


def preprocess(df: pd.DataFrame, ticker: str,
            fit: bool = False) -> tuple[np.ndarray, np.ndarray, MinMaxScaler]:

    df = df[FEATURES].dropna()

    if len(df) < SEQ_LEN + 1:
        raise ValueError(
            f"Not enough rows to build sequences for '{ticker}': "
            f"need {SEQ_LEN + 1}, got {len(df)}"
        )

    if fit:
        scaler = MinMaxScaler()
        scaled = scaler.fit_transform(df)
        save_scaler(scaler, ticker)
    else:
        scaler = load_scaler(ticker)
        scaled = scaler.transform(df)

    target_idx = FEATURES.index(TARGET)
    X, y = [], []

    for i in range(SEQ_LEN, len(scaled)):
        X.append(scaled[i - SEQ_LEN:i])   # (SEQ_LEN, n_features)
        y.append(scaled[i, target_idx])   # next close_price scaled

    return np.array(X), np.array(y), scaler


def inverse_close(scaler: MinMaxScaler, value: float) -> float:
    """Inverse-transform a single scaled close_price back to real price."""
    target_idx = FEATURES.index(TARGET)
    dummy = np.zeros((1, len(FEATURES)))
    dummy[0, target_idx] = value
    return scaler.inverse_transform(dummy)[0, target_idx]


def build_inference_window(df: pd.DataFrame,
                        ticker: str) -> np.ndarray:
    df = df[FEATURES].dropna().tail(SEQ_LEN)

    if len(df) < SEQ_LEN:
        raise ValueError(
            f"Not enough rows for inference on '{ticker}': "
            f"need {SEQ_LEN}, got {len(df)}"
        )

    scaler = load_scaler(ticker)
    scaled = scaler.transform(df)
    return scaled[np.newaxis, :, :]   # (1, SEQ_LEN, n_features)