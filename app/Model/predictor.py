import os
import keras
import numpy as np

from config       import STOCK_TICKERS
from preprocessor import load_scaler, inverse_close, build_inference_window

MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_models")


def load_model(ticker: str) -> keras.Model:
    path = os.path.join(MODEL_DIR, f"lstm_{ticker}.keras")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"No saved model for '{ticker}'. Run: python main.py train"
        )
    return keras.models.load_model(path)


def predict_next_price(ticker: str, df) -> dict:
    if ticker not in STOCK_TICKERS:
        raise ValueError(
            f"'{ticker}' is not in STOCK_TICKERS. "
            f"Cannot predict without price data."
        )

    model  = load_model(ticker)
    scaler = load_scaler(ticker)

    window      = build_inference_window(df, ticker)
    scaled_pred = model.predict(window, verbose=0)[0][0]
    predicted   = inverse_close(scaler, scaled_pred)

    current    = float(df["close_price"].iloc[-1])
    change_pct = ((predicted - current) / current) * 100

    return {
    "ticker":          ticker,
    "current_price":   float(round(current, 4)),      
    "predicted_price": float(round(predicted, 4)),    
    "change_pct":      float(round(change_pct, 4)),   
}