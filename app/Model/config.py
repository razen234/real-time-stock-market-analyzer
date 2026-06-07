# ── Single source of truth for all tickers ──────────────────────────────────

# Tickers with BOTH price streaming (Kafka) AND sentiment scraping
STOCK_TICKERS = {
    "LASE":    "lase laser",
    "BTC-USD": "bitcoin btc crypto",
    "GME":     "gamestop gme",
}

# Tickers with sentiment scraping ONLY (no Kafka price stream yet)
SENTIMENT_ONLY = {
    "ETH-USD": "ethereum eth crypto",
    "META":    "meta facebook",
}

# All sentiment tickers (scraper uses this)
ALL_SENTIMENT_TICKERS = {**STOCK_TICKERS, **SENTIMENT_ONLY}

# LSTM settings
SEQ_LEN       = 60    # lookback window in minutes
POLL_INTERVAL = 60    # seconds between real-time prediction cycles
EPOCHS        = 50
BATCH_SIZE    = 32

# Alert thresholds
BUY_THRESHOLD  =  1.5   # % predicted gain  → BUY
SELL_THRESHOLD = -1.5   # % predicted drop  → SELL