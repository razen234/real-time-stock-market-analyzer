import time
from datetime import datetime

from config      import STOCK_TICKERS, POLL_INTERVAL, SEQ_LEN
from data_loader import load_merged, save_prediction
from predictor   import predict_next_price
from alert_engine import evaluate_signal

# ✅ Tracks latest candle timestamp per ticker
# If timestamp hasn't changed → no new candle → skip prediction
_last_candle_time = {}


def run_once(ticker: str):
    try:
        # ✅ latest_only=True → always reads newest 200 rows from DB
        df = load_merged(ticker, limit=200, latest_only=True)

        if len(df) < SEQ_LEN:
            print(f"  [{ticker}] Not enough rows yet "
                  f"({len(df)}/{SEQ_LEN}) — waiting for more data")
            return

        # ✅ Check if a new candle arrived since last cycle
        latest_candle = str(df.index[-1])

        if _last_candle_time.get(ticker) == latest_candle:
            print(f"  [{ticker}] No new candle since last cycle "
                  f"(market may be closed) — skipping")
            return

        # ✅ New candle found — update tracker and predict
        _last_candle_time[ticker] = latest_candle

        prediction = predict_next_price(ticker, df)
        alert      = evaluate_signal(prediction)

        print(f"  [{ticker}] "
              f"Current: {prediction['current_price']} | "
              f"Predicted: {prediction['predicted_price']} | "
              f"Change: {prediction['change_pct']:+.2f}% | "
              f"Signal: {alert['signal']} | "
              f"Conf: {alert['confidence']}%")

        save_prediction(
            ticker          = ticker,
            predicted_price = prediction["predicted_price"],
            signal          = alert["signal"],
            confidence      = alert["confidence"],
        )

    except FileNotFoundError as e:
        print(f"  [{ticker}] Model not found: {e}")
    except ValueError as e:
        print(f"  [{ticker}] Value error: {e}")
    except Exception as e:
        print(f"  [{ticker}] Unexpected error: {e}")


def run_loop():
    print("Real-time prediction engine started. Ctrl+C to stop.\n")
    print(f"   Tickers      : {list(STOCK_TICKERS.keys())}")
    print(f"   Poll interval: {POLL_INTERVAL}s")
    print(f"   Rows fetched : latest 200 per cycle\n")

    cycle = 1
    while True:
        print(f"=== Cycle #{cycle}  "
              f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")

        for ticker in STOCK_TICKERS:
            run_once(ticker)

        print(f"Sleeping {POLL_INTERVAL}s...\n")
        cycle += 1
        time.sleep(POLL_INTERVAL)