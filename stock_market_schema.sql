
CREATE TABLE IF NOT EXISTS tickers (
    ticker          VARCHAR(20)     PRIMARY KEY,
    name            VARCHAR(100)    NOT NULL,
    asset_type      VARCHAR(20)     NOT NULL    -- 'stock' | 'crypto'
                    CHECK (asset_type IN ('stock', 'crypto')),
    exchange        VARCHAR(20),                -- 'NYSE' | 'NASDAQ' | 'CRYPTO'
    active          BOOLEAN         DEFAULT TRUE,
    created_at      TIMESTAMP       DEFAULT NOW()
);



CREATE TABLE IF NOT EXISTS stock_prices (
    id              SERIAL          PRIMARY KEY,
    symbol          VARCHAR(20)     NOT NULL,
    market_time     TIMESTAMP       NOT NULL,
    open_price      DOUBLE PRECISION,
    high_price      DOUBLE PRECISION,
    low_price       DOUBLE PRECISION,
    close_price     DOUBLE PRECISION,
    adj_close       DOUBLE PRECISION,
    volume          BIGINT,

    -- Foreign key to tickers
    CONSTRAINT fk_stock_ticker
        FOREIGN KEY (symbol)
        REFERENCES tickers(ticker)
        ON DELETE CASCADE,

    -- No duplicate candles for same symbol + minute
    CONSTRAINT uq_symbol_market_time
        UNIQUE (symbol, market_time)
);


CREATE TABLE IF NOT EXISTS news_sentiment (
    id                  SERIAL          PRIMARY KEY,
    ticker              VARCHAR(20)     NOT NULL,
    headline            TEXT            NOT NULL,
    summary             TEXT,
    source              VARCHAR(100)    DEFAULT 'Yahoo Finance',
    url                 TEXT,
    headline_date       TIMESTAMP,              -- when article was published
    fetched_at          TIMESTAMP       DEFAULT NOW(),  -- when we scraped it
    sentiment_label     VARCHAR(20),            -- 'positive' | 'negative' | 'neutral'
                        CHECK (sentiment_label IN ('positive', 'negative', 'neutral')),
    sentiment_score     DOUBLE PRECISION,       -- signed: + positive, - negative
    raw_score           DOUBLE PRECISION,       -- FinBERT confidence 0.0 → 1.0

    -- Foreign key to tickers
    CONSTRAINT fk_sentiment_ticker
        FOREIGN KEY (ticker)
        REFERENCES tickers(ticker)
        ON DELETE CASCADE,

    -- No duplicate headlines for same ticker
    CONSTRAINT uq_ticker_headline
        UNIQUE (ticker, headline)
);


CREATE TABLE IF NOT EXISTS predictions (
    id                  SERIAL          PRIMARY KEY,
    ticker              VARCHAR(20)     NOT NULL,
    predicted_price     DOUBLE PRECISION,
    signal              VARCHAR(10)     NOT NULL
                        CHECK (signal IN ('BUY', 'SELL', 'HOLD')),
    confidence          DOUBLE PRECISION,       -- 0 → 100
    predicted_at        TIMESTAMP       DEFAULT NOW(),

    -- Foreign key to tickers
    CONSTRAINT fk_pred_ticker
        FOREIGN KEY (ticker)
        REFERENCES tickers(ticker)
        ON DELETE CASCADE
);

