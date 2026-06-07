# from kafka import KafkaConsumer
# import json
# import sys
# sys.path.insert(0,"C:\\Users\\Acer\\Desktop\\real_time_stock_market_analyzer\\app\\database")

# from insert_data import insert_stock

# consumer = KafkaConsumer(
#     'stock_prices',
#     bootstrap_servers='localhost:9092',
#     value_deserializer=lambda x: json.loads(x.decode('utf-8'))
# )

# for message in consumer:

#     data = message.value

#     insert_stock(data)

#     print("Inserted:", data)

from kafka import KafkaConsumer
import json
import sys

sys.path.insert(
    0,
    r"C:\Users\Acer\Desktop\real_time_stock_market_analyzer\app\database"
)

from insert_data import insert_stock

consumer = KafkaConsumer(
    "stock_prices",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda x: json.loads(
        x.decode("utf-8")
    ),
    auto_offset_reset="latest",
    enable_auto_commit=True
)

print("Consumer Started...")

for message in consumer:

    try:

        data = message.value

        insert_stock(data)

        print(
            f"""
Inserted:
Symbol       : {data['symbol']}
Market Time  : {data['market_time']}
Open Price   : {data['open_price']}
High Price   : {data['high_price']}
Low Price    : {data['low_price']}
Close Price  : {data['close_price']}
Adj Close    : {data['adj_close']}
Volume       : {data['volume']}
            """
        )

    except Exception as e:

        print(
            f"Consumer Error: {e}"
        )