import sys
import pandas as pd
from sqlalchemy import text

sys.path.insert(
    0,
    r"C:\Users\Acer\Desktop\real_time_stock_market_analyzer\app\database"
)
from db_connection import engine
from config import SEQ_LEN


def load_stock_prices(ticker: str, limit: int = 2000) -> pd.DataFrame:
    """
    TRAINING mode — loads oldest N rows (full history).
    ORDER ASC + LIMIT = rows 1 → N
    """
    query = text("""
        SELECT market_time, open_price, high_price, low_price,
               close_price, adj_close, volume
        FROM stock_prices
        WHERE symbol = :ticker
        ORDER BY market_time ASC
        LIMIT :limit
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={
            "ticker": ticker,
            "limit":  limit
        })
    df["market_time"] = pd.to_datetime(df["market_time"])
    df = df.set_index("market_time").sort_index()
    return df


def load_latest_stock_prices(ticker: str, limit: int = 200) -> pd.DataFrame:
    """
    PREDICTION mode — loads newest N rows (latest candles only).
    Subquery: ORDER DESC + LIMIT = newest N rows
    Outer:    flips back to ASC so LSTM reads oldest → newest
    """
    query = text("""
        SELECT market_time, open_price, high_price, low_price,
               close_price, adj_close, volume
        FROM (
            SELECT market_time, open_price, high_price, low_price,
                   close_price, adj_close, volume
            FROM stock_prices
            WHERE symbol = :ticker
            ORDER BY market_time DESC
            LIMIT :limit
        ) sub
        ORDER BY market_time ASC
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={
            "ticker": ticker,
            "limit":  limit
        })
    df["market_time"] = pd.to_datetime(df["market_time"])
    df = df.set_index("market_time").sort_index()
    return df


def load_sentiment_scores(ticker: str, limit: int = 2000) -> pd.DataFrame:
    """Load latest sentiment scores for one ticker."""
    query = text("""
        SELECT headline_date, sentiment_score
        FROM news_sentiment
        WHERE ticker = :ticker
        AND headline_date IS NOT NULL
        ORDER BY headline_date ASC
        LIMIT :limit
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={
            "ticker": ticker,
            "limit":  limit
        })
    df["headline_date"] = pd.to_datetime(df["headline_date"])
    df = df.set_index("headline_date").sort_index()
    return df


def load_merged(ticker: str, limit: int = 2000,
                latest_only: bool = False) -> pd.DataFrame:
    """
    Merge stock prices + sentiment into one DataFrame.

    latest_only=False → TRAINING   (oldest N rows, full history)
    latest_only=True  → PREDICTION (newest N rows, latest candles)
    """
    # ✅ Choose correct loader based on mode
    if latest_only:
        prices = load_latest_stock_prices(ticker, limit)
        if not prices.empty:
            print(f"  [{ticker}] PREDICTION mode — "
                  f"{len(prices)} rows loaded | "
                  f"{prices.index[0].strftime('%H:%M')} → "
                  f"{prices.index[-1].strftime('%H:%M')}")
    else:
        prices = load_stock_prices(ticker, limit)
        if not prices.empty:
            print(f"  [{ticker}] TRAINING mode — "
                  f"{len(prices)} rows loaded | "
                  f"{prices.index[0].strftime('%Y-%m-%d')} → "
                  f"{prices.index[-1].strftime('%Y-%m-%d')}")

    # ✅ Guard — fail loudly if no price data
    if prices.empty:
        raise ValueError(
            f"No stock price data found for '{ticker}'.\n"
            f"Only use tickers your Kafka producer streams: "
            f"LASE, BTC-USD, GME."
        )

    sentiment = load_sentiment_scores(ticker, limit)

    if sentiment.empty:
        print(f"  [{ticker}] No sentiment data — using 0.0")
        prices["sentiment_score"] = 0.0
        return prices

    # Resample sentiment to per-minute, forward-fill gaps
    sent_resampled = (
        sentiment["sentiment_score"]
        .resample("1min")
        .mean()
        .reindex(prices.index, method="ffill")
        .fillna(0.0)
        .rename("sentiment_score")
    )

    merged = prices.join(sent_resampled, how="left").fillna(0.0)
    return merged


def save_prediction(ticker: str, predicted_price: float,
                    signal: str, confidence: float):
    """Save one prediction row to the predictions table."""
    query = text("""
        INSERT INTO predictions
            (ticker, predicted_price, signal, confidence, predicted_at)
        VALUES
            (:ticker, :predicted_price, :signal, :confidence, NOW())
    """)
    with engine.connect() as conn:
        conn.execute(query, {
            "ticker":          ticker,
            "predicted_price": float(predicted_price),
            "signal":          signal,
            "confidence":      float(confidence),
        })
        conn.commit()