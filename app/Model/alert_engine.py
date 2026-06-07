import sys
import logging
import os
from config import BUY_THRESHOLD, SELL_THRESHOLD


sys.stdout.reconfigure(encoding='utf-8')

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    handlers=[
        logging.FileHandler("logs/alerts.log", encoding='utf-8'),  
        logging.StreamHandler(sys.stdout),                          
    ]
)


def evaluate_signal(prediction: dict) -> dict:
    ticker     = prediction["ticker"]
    change_pct = prediction["change_pct"]
    current    = prediction["current_price"]
    predicted  = prediction["predicted_price"]

    if change_pct >= BUY_THRESHOLD:
        signal     = "BUY"
        confidence = min(100.0, round(abs(change_pct) / BUY_THRESHOLD * 50, 1))
        tag        = "[BUY] "
    elif change_pct <= SELL_THRESHOLD:
        signal     = "SELL"
        confidence = min(100.0, round(abs(change_pct) / abs(SELL_THRESHOLD) * 50, 1))
        tag        = "[SELL]"
    else:
        signal     = "HOLD"
        confidence = round(50.0 - abs(change_pct) * 10, 1)
        tag        = "[HOLD]"

    alert = {
        "ticker":     ticker,
        "signal":     signal,
        "confidence": confidence,
        "current":    current,
        "predicted":  predicted,
        "change_pct": change_pct,
    }

    _log(alert, tag)
    return alert


def _log(alert: dict, tag: str): 
    msg = (
        f"{tag} [{alert['ticker']:7s}] {alert['signal']:4s} | "
        f"Now: {alert['current']:>12.4f}  ->  "      
        f"Pred: {alert['predicted']:>12.4f} | "
        f"{alert['change_pct']:+.2f}% | "
        f"Conf: {alert['confidence']}%"
    )
    if alert["signal"] in ("BUY", "SELL"):
        logging.warning(msg)
    else:
        logging.info(msg)