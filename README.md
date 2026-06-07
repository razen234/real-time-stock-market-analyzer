# 📈 Real-Time Stock Market Analyzer

A full end-to-end real-time stock market analysis pipeline that streams live price data, performs NLP-based sentiment analysis on financial news, trains LSTM neural networks for price prediction, and generates BUY/SELL/HOLD trading signals — all visualized in a Power BI dashboard.

---

## 🏗️ Architecture

```
Yahoo Finance (yfinance)
        │
        ▼
  Kafka Producer          Yahoo Finance RSS
  (price stream)          (news articles)
        │                       │
        ▼                       ▼
  Kafka Topic            FinBERT Sentiment
  stock_prices            Analysis Model
        │                       │
        ▼                       ▼
  Kafka Consumer    ──►   PostgreSQL Database
                          ├── stock_prices
                          ├── news_sentiment
                          └── predictions
                                 │
                                 ▼
                          LSTM Model Engine
                          ├── data_loader.py
                          ├── preprocessor.py
                          ├── trainer.py
                          ├── predictor.py
                          └── alert_engine.py
                                 │
                                 ▼
                          Power BI Dashboard
                          ├── Overview Page
                          ├── Deep Analysis Page
                          └── AI Prediction Center
```

---

## ✨ Features

- **Real-time price streaming** via Apache Kafka for LASE, BTC-USD and GME
- **FinBERT sentiment analysis** on live Yahoo Finance RSS news headlines
- **LSTM neural network** predicts next-minute close price per ticker
- **BUY / SELL / HOLD signals** with confidence scores
- **Auto-retraining** every 6 hours when new data is available
- **PostgreSQL storage** for prices, sentiment scores and predictions
- **Power BI dashboard** with Overview, Deep Analysis and AI Prediction Center pages
- **Single command startup** — one `run_all.py` starts everything

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Price streaming | Apache Kafka + yfinance |
| News sentiment | FinBERT (ProsusAI/finbert) via HuggingFace |
| Database | PostgreSQL + SQLAlchemy |
| ML model | LSTM (Keras/TensorFlow) |
| Data processing | Pandas, NumPy, Scikit-learn |
| Dashboard | Microsoft Power BI |
| Language | Python 3.11 |

---

## 📁 Project Structure

```
real-time-stock-market-analyzer/
│
├── run_all.py                          ← single entry point
│
├── app/
│   ├── database/
│   │   └── db_connection.py            ← PostgreSQL connection
│   │
│   ├── producer/
│   │   └── producer.py                 ← Kafka price producer
│   │
│   ├── consumer/
│   │   └── consumer.py                 ← Kafka consumer → PostgreSQL
│   │
│   ├── sentiment/
│   │   └── sentiment_scraper.py        ← RSS scraper + FinBERT
│   │
│   └── Model/
│       ├── config.py                   ← single source of truth
│       ├── data_loader.py              ← loads + merges DB data
│       ├── preprocessor.py             ← scaling + sequence building
│       ├── trainer.py                  ← LSTM training
│       ├── predictor.py                ← live price prediction
│       ├── alert_engine.py             ← BUY/SELL/HOLD logic
│       ├── realtime_runner.py          ← prediction loop
│       ├── main.py                     ← train or predict entry
│       ├── saved_models/               ← trained .keras files
│       │   ├── lstm_LASE.keras
│       │   ├── lstm_BTC-USD.keras
│       │   └── lstm_GME.keras
│       └── saved_scalers/              ← fitted MinMaxScaler .pkl files
│           ├── scaler_LASE.pkl
│           ├── scaler_BTC-USD.pkl
│           └── scaler_GME.pkl
│
├── sql/
│   └── stock_market_schema.sql         ← complete DB schema + views
│
├── dashboard/
│   └── nexus_trade_dashboard.html      ← HTML demo dashboard
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.11+
- Apache Kafka running on `localhost:9092`
- PostgreSQL running on `localhost:5432`
- Power BI Desktop (for dashboard)

### 1. Clone the repository
```bash
git clone https://github.com/razen234/real-time-stock-market-analyzer.git
cd real-time-stock-market-analyzer
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure database connection
Edit `app/database/db_connection.py`:
```python
DB_NAME = "your_db_name"
DB_USER = "your_db_user"
DB_PASS = "your_db_password"
```

### 4. Create database tables
```bash
psql -U your_user -d your_db -f sql/stock_market_schema.sql
```

### 5. Start Kafka broker
```bash
# Windows
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

### 6. Run the full pipeline
```bash
python run_all.py
```

This starts all components automatically:
- Kafka producer (price data)
- Kafka consumer (saves to DB)
- Sentiment scraper (news data)
- Auto trainer (retrains every 6 hours)
- Prediction engine (live signals)

---

## 🤖 ML Pipeline

### Training
```bash
cd app/Model
python main.py train
```

### Prediction (live loop)
```bash
python main.py predict
```

### Both in sequence
```bash
python main.py both
```

---

## 📊 Database Schema

```sql
tickers          ← master ticker list (LASE, BTC-USD, GME)
    │
    ├── stock_prices      ← OHLCV per minute from Kafka
    ├── news_sentiment    ← FinBERT scores per article
    └── predictions       ← LSTM BUY/SELL/HOLD per cycle
```

**Key views:**
- `v_dashboard` — joins all 3 tables for Power BI
- `v_sentiment_24h` — 24-hour sentiment average
- `v_turnover_today` — daily volume and dollar turnover
- `v_prediction_accuracy` — predicted vs actual error %

---

## 📉 Model Details

| Parameter | Value |
|---|---|
| Architecture | 2-layer LSTM + BatchNorm + Dropout |
| Input features | open, high, low, close, volume, sentiment_score |
| Sequence length | 60 minutes lookback |
| Output | Next-minute close price |
| Optimizer | Adam |
| Loss | MSE |
| Auto-retrain | Every 6 hours |
| Min rows to train | 300 per ticker |

---

## 🚦 Signal Logic

| Signal | Condition | Meaning |
|---|---|---|
| 🟢 BUY | Predicted change > +1.5% | Model expects price rise |
| 🔴 SELL | Predicted change < -1.5% | Model expects price drop |
| 🟡 HOLD | Change within ±1.5% | No strong directional signal |

---

## 📋 Requirements

```
tensorflow
keras
scikit-learn
pandas
numpy
kafka-python
yfinance
feedparser
transformers
torch
sqlalchemy
psycopg2-binary
```

---

## ⚠️ Disclaimer

This project is built for **educational and research purposes only**. The BUY/SELL/HOLD signals generated by this system are **not financial advice**. Do not use this system to make real trading decisions. Always consult a qualified financial advisor before investing.

---

## 👤 Author

**razen234**
- GitHub: [@razen234](https://github.com/razen234)

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
