import os
import keras
from keras.models import Sequential
from keras.layers import LSTM, Dense, Dropout, Input, BatchNormalization
from keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau

from config       import STOCK_TICKERS, SEQ_LEN, EPOCHS, BATCH_SIZE
from data_loader  import load_merged      # ← latest_only=False by default
from preprocessor import preprocess, FEATURES

MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_models")
os.makedirs(MODEL_DIR, exist_ok=True)


def get_model_path(ticker: str) -> str:
    return os.path.join(MODEL_DIR, f"lstm_{ticker}.keras")


def build_model(n_features: int) -> keras.Model:
    model = Sequential([
        Input(shape=(SEQ_LEN, n_features)),
        LSTM(128, return_sequences=True),
        BatchNormalization(),
        Dropout(0.2),
        LSTM(64, return_sequences=False),
        BatchNormalization(),
        Dropout(0.2),
        Dense(32, activation="relu"),
        Dense(1),
    ])
    model.compile(optimizer="adam", loss="mse", metrics=["mae"])
    return model


def train(ticker: str):
    print(f"\n{'='*52}")
    print(f"  Training LSTM -> {ticker}")
    print(f"{'='*52}")

    if ticker not in STOCK_TICKERS:
        print(f"  [{ticker}] Not in STOCK_TICKERS — skipping.")
        return

    try:
        # ✅ latest_only=False → uses full history for training
        df = load_merged(ticker, limit=2000, latest_only=False)
    except ValueError as e:
        print(f"  [{ticker}] {e}")
        return

    try:
        X, y, _ = preprocess(df, ticker, fit=True)
    except ValueError as e:
        print(f"  [{ticker}] {e}")
        return

    if len(X) < 50:
        print(f"  [{ticker}] Not enough sequences ({len(X)}) — "
            f"need at least 50. Collect more data first.")
        return

    # 80/20 train-val split
    split   = int(len(X) * 0.8)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]

    print(f"  Total sequences : {len(X)}")
    print(f"  Train sequences : {len(X_train)}")
    print(f"  Val sequences   : {len(X_val)}")
    print(f"  Features        : {FEATURES}")

    model      = build_model(n_features=len(FEATURES))
    model_path = get_model_path(ticker)

    callbacks = [
        EarlyStopping(patience=8, restore_best_weights=True, verbose=1),
        ModelCheckpoint(model_path, save_best_only=True, verbose=1),
        ReduceLROnPlateau(factor=0.5, patience=4, verbose=1),
    ]

    model.fit(
        X_train, y_train,
        validation_data = (X_val, y_val),
        epochs          = EPOCHS,
        batch_size      = BATCH_SIZE,
        callbacks       = callbacks,
        verbose         = 1,
    )

    print(f"\n  Model saved -> saved_models/lstm_{ticker}.keras")


if __name__ == "__main__":
    for t in STOCK_TICKERS:
        train(t)