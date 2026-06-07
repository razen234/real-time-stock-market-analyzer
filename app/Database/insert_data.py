# from sqlalchemy import text
# from db_connection import engine

# def insert_stock(data):

#     with engine.connect() as conn:

#         query = text("""
#             INSERT INTO stock_prices(symbol, price, volume)
#             VALUES(:symbol, :price, :volume)
#         """)

#         conn.execute(query, data)

#         conn.commit()

from sqlalchemy import text
from db_connection import engine

def insert_stock(data):

    with engine.connect() as conn:

        query = text("""

        INSERT INTO stock_prices (

            symbol,
            market_time,
            open_price,
            high_price,
            low_price,
            close_price,
            adj_close,
            volume

        )

        VALUES (

            :symbol,
            :market_time,
            :open_price,
            :high_price,
            :low_price,
            :close_price,
            :adj_close,
            :volume

        )

        """)

        conn.execute(query, data)

        conn.commit()