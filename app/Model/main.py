import sys
from config          import STOCK_TICKERS
from trainer         import train
from realtime_runner import run_loop


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "predict"

    if mode not in ("train", "predict", "both"):
        print("Usage: python main.py [train | predict | both]")
        sys.exit(1)

    if mode in ("train", "both"):
        print("Training mode\n")
        for ticker in STOCK_TICKERS:
            train(ticker)
        print("\n All models trained.\n")

    if mode in ("predict", "both"):
        print("Starting prediction loop\n")
        run_loop()