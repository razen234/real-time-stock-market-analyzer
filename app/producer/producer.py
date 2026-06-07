# from kafka import KafkaProducer
# import yfinance as yf
# import json
# import time

# producer = KafkaProducer(
#     bootstrap_servers='localhost:9092',
#     value_serializer=lambda v: json.dumps(v).encode('utf-8')
# )

# ticker = yf.Ticker("AAPL")

# while True:

#     data = ticker.history(period="1d", interval="1m")

#     latest = data.tail(1)

#     stock_data = {
#         "symbol": "AAPL",
#         "price": float(latest['Close'].iloc[0]),
#         "volume": int(latest['Volume'].iloc[0])
#     }

#     producer.send("stock_prices", stock_data)

#     print(stock_data)

#     time.sleep(10)

# from kafka import KafkaProducer
# import yfinance as yf
# import json
# import time
# from datetime import datetime

# producer = KafkaProducer(
#     bootstrap_servers='localhost:9092',
#     value_serializer=lambda v: json.dumps(v).encode('utf-8')
# )

# symbols = ["LASE", "BTC-USD", "GME"]

# while True:

#     for symbol in symbols:

#         try:

#             ticker = yf.Ticker(symbol)

#             data = ticker.history(
#                 period="1d",
#                 interval="1m"
#             )

#             if data.empty:
#                 print(f"No data available for {symbol}")
#                 continue

#             latest = data.tail(1)

#             stock_data = {

#                 "symbol": symbol,

#                 # CURRENT TIME
#                 "market_time": datetime.now().strftime(
#                     "%Y-%m-%d %H:%M:%S.%f"
#                 ),

#                 "open_price": float(
#                     latest["Open"].iloc[0]
#                 ),

#                 "high_price": float(
#                     latest["High"].iloc[0]
#                 ),

#                 "low_price": float(
#                     latest["Low"].iloc[0]
#                 ),

#                 "close_price": float(
#                     latest["Close"].iloc[0]
#                 ),

#                 "adj_close": float(
#                     latest["Close"].iloc[0]
#                 ),

#                 "volume": int(
#                     latest["Volume"].iloc[0]
#                 )
#             }

#             producer.send(
#                 "stock_prices",
#                 stock_data
#             )

#             producer.flush()

#             print("Sent:", stock_data)

#         except Exception as e:

#             print(
#                 f"Error fetching {symbol}: {e}"
#             )

#     time.sleep(10)

# zero volume skip idea -------------------
from kafka import KafkaProducer
import yfinance as yf
import json
import time

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

symbols  = ["LASE", "BTC-USD", "GME"]
last_sent = {}  

while True:
    for symbol in symbols:
        try:
            ticker = yf.Ticker(symbol)
            data   = ticker.history(period="1d", interval="1m")

            if data.empty:
                print(f"[{symbol}] No data available")
                continue

            latest = data[data["Volume"] > 0].tail(1)
            if latest.empty:
                print(f"[{symbol}] No non-zero volume data")
                continue

            
            candle_time = latest.index[0].strftime("%Y-%m-%d %H:%M:%S")

            
            if last_sent.get(symbol) == candle_time:
                print(f"[{symbol}] No new candle yet, skipping.")
                continue

            stock_data = {
                "symbol":      symbol,
                "market_time": candle_time,                       
                "open_price":  float(latest["Open"].iloc[0]),
                "high_price":  float(latest["High"].iloc[0]),
                "low_price":   float(latest["Low"].iloc[0]),
                "close_price": float(latest["Close"].iloc[0]),
                "adj_close":   float(latest["Close"].iloc[0]),
                "volume":      int(latest["Volume"].iloc[0])
            }

            producer.send("stock_prices",
                        key=symbol.encode(),
                        value=stock_data)
            last_sent[symbol] = candle_time  
            print(stock_data)

        except Exception as e:
            print(f"[{symbol}] Error: {e}")

    producer.flush()
    time.sleep(10)



#     #Alppan
#     #api = PK25AUJIOH5HCGOKE35ZE5IEJU
#     # secret = BpJZLFW4mMduhkMSBXA6vgc4o2QqYUZkKMT7KYip4hii
    
#     # pip install alpaca-trade-api kafka-python
# from kafka import KafkaProducer
# from alpaca.data.live import StockDataStream, CryptoDataStream
# import json, asyncio

# producer = KafkaProducer(
#     bootstrap_servers='localhost:9092',
#     value_serializer=lambda v: json.dumps(v).encode('utf-8')
# )

# API_KEY = "PK25AUJIOH5HCGOKE35ZE5IEJU"
# API_SECRET = "BpJZLFW4mMduhkMSBXA6vgc4o2QqYUZkKMT7KYip4hii"

# # ✅ True WebSocket push — data arrives the moment it's available
# stock_stream = StockDataStream(API_KEY, API_SECRET)
# crypto_stream = CryptoDataStream(API_KEY, API_SECRET)

# async def on_bar(bar):
#     """Called automatically on every new 1-min candle"""
#     stock_data = {
#         "symbol":      bar.symbol,
#         "market_time": bar.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
#         "open_price":  float(bar.open),
#         "high_price":  float(bar.high),
#         "low_price":   float(bar.low),
#         "close_price": float(bar.close),
#         "volume":      int(bar.volume),
#         "vwap":        float(bar.vwap)   # bonus: volume-weighted avg price
#     }
#     producer.send(
#         "stock_prices",
#         key=bar.symbol.encode(),   # partition by symbol
#         value=stock_data
#     )
#     producer.flush()
#     print(f"✅ Sent: {stock_data}")

# async def on_crypto_bar(bar):
#     await on_bar(bar)  # reuse same handler

# # Subscribe to symbols
# stock_stream.subscribe_bars(on_bar, "LASE", "GME")
# crypto_stream.subscribe_bars(on_crypto_bar, "BTC/USD")

# # Run both streams concurrently
# async def main():
#     await asyncio.gather(
#         stock_stream._run_forever(),
#         crypto_stream._run_forever()
#     )

# asyncio.run(main())