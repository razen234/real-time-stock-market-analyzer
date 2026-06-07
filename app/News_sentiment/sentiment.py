import sys
import time
import feedparser
from datetime import datetime
from email.utils import parsedate_to_datetime
from transformers import pipeline
from sqlalchemy import text

sys.path.insert(
    0,
    r"C:\Users\Acer\Desktop\real_time_stock_market_analyzer\app\database"
)
from db_connection import engine

# ─── Config ───────────────────────────────────────────────
TICKERS = {
    "LASE":    "lase laser",
    "GME":     "gamestop gme",
    "BTC-USD": "bitcoin btc crypto",
    "ETH-USD": "ethereum eth crypto",
    "META":    "meta facebook",
}

FETCH_INTERVAL = 300   # seconds between full fetch cycles (5 min)

pipe = pipeline(
    task="text-classification",
    model="ProsusAI/finbert"
)

# ─── RSS URL builder ──────────────────────────────────────
def get_rss_url(ticker: str) -> str:
    return (
        f"https://feeds.finance.yahoo.com/rss/2.0/headline"
        f"?s={ticker}&region=US&lang=en-US"
    )

# ─── Parse published date safely ──────────────────────────
def parse_date(entry) -> datetime | None:
    try:
        return parsedate_to_datetime(entry.published)
    except Exception:
        return None

# ─── Compute signed sentiment score ───────────────────────
def compute_score(label: str, raw: float) -> float:
    """
    positive → +raw_score
    negative → -raw_score
    neutral  →  0.0
    """
    if label == "positive":
        return +raw
    elif label == "negative":
        return -raw
    return 0.0

# ─── Save one article to PostgreSQL ───────────────────────
def save_sentiment(
    ticker: str,
    headline: str,
    summary: str,
    url: str,
    headline_date: datetime,
    label: str,
    signed_score: float,
    raw_score: float,
):
    with engine.connect() as conn:
        query = text("""
            INSERT INTO news_sentiment
                (ticker, headline, summary, source, url,
                    headline_date, sentiment_label, sentiment_score, raw_score)
            VALUES
                (:ticker, :headline, :summary, :source, :url,
                :headline_date, :sentiment_label, :sentiment_score, :raw_score)
            ON CONFLICT (ticker, headline) DO NOTHING
        """)
        conn.execute(query, {
            "ticker":          ticker,
            "headline":        headline,
            "summary":         summary,
            "source":          "Yahoo Finance",
            "url":             url,
            "headline_date":   headline_date,
            "sentiment_label": label,
            "sentiment_score": signed_score,
            "raw_score":       raw_score,
        })
        conn.commit()

# ─── Process one ticker ────────────────────────────────────
def process_ticker(ticker: str, keywords: str):
    rss_url = get_rss_url(ticker)
    feed = feedparser.parse(rss_url)

    if not feed.entries:
        print(f"  [{ticker}] ⚠️  No RSS entries returned.")
        return

    keyword_list = keywords.lower().split()
    saved = 0
    skipped = 0

    for entry in feed.entries:
        summary = getattr(entry, "summary", "")
        title   = getattr(entry, "title",   "")
        text_to_check = (title + " " + summary).lower()

        # only process articles mentioning at least one keyword
        if not any(kw in text_to_check for kw in keyword_list):
            skipped += 1
            continue

        # FinBERT inference (truncate to 512 chars)
        result     = pipe(summary[:512] or title[:512])[0]
        label      = result["label"]
        raw_score  = result["score"]
        signed     = compute_score(label, raw_score)
        pub_date   = parse_date(entry)

        print(f"  [{ticker}] {label.upper():8s} {signed:+.4f} | {title[:70]}")

        save_sentiment(
            ticker       = ticker,
            headline     = title,
            summary      = summary,
            url          = getattr(entry, "link", ""),
            headline_date= pub_date,
            label        = label,
            signed_score = signed,
            raw_score    = raw_score,
        )
        saved += 1

    print(f"  [{ticker}] ✅ Saved: {saved}  |  Skipped (no keyword): {skipped}")

# ─── Summary query after each cycle ───────────────────────
def print_summary():
    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT
                ticker,
                COUNT(*)                        AS articles,
                ROUND(AVG(sentiment_score)::numeric, 4) AS avg_score,
                SUM(CASE WHEN sentiment_label='positive' THEN 1 ELSE 0 END) AS pos,
                SUM(CASE WHEN sentiment_label='negative' THEN 1 ELSE 0 END) AS neg,
                SUM(CASE WHEN sentiment_label='neutral'  THEN 1 ELSE 0 END) AS neu
            FROM news_sentiment
            GROUP BY ticker
            ORDER BY ticker
        """)).fetchall()

    print("\n── Sentiment Summary ─────────────────────────────────")
    print(f"{'Ticker':<10} {'Articles':>8} {'Avg Score':>10} {'Pos':>5} {'Neg':>5} {'Neu':>5}")
    print("-" * 50)
    for row in rows:
        print(f"{row.ticker:<10} {row.articles:>8} {row.avg_score:>10} {row.pos:>5} {row.neg:>5} {row.neu:>5}")
    print()

# ─── Main loop ────────────────────────────────────────────
def main():
    print("🚀 Sentiment scraper started. Press Ctrl+C to stop.\n")
    cycle = 1

    while True:
        print(f"═══ Cycle #{cycle}  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ═══")

        for ticker, keywords in TICKERS.items():
            process_ticker(ticker, keywords)

        print_summary()

        cycle += 1
        print(f"⏳ Sleeping {FETCH_INTERVAL}s until next cycle...\n")
        time.sleep(FETCH_INTERVAL)

if __name__ == "__main__":
    main()