import psycopg2
import requests
from datetime import datetime
import time
import os

# Railway PostgreSQL connection from environment variables
conn = psycopg2.connect(
    host=os.getenv("PGHOST"),
    database=os.getenv("PGDATABASE"),
    user=os.getenv("PGUSER"),
    password=os.getenv("PGPASSWORD"),
    port=os.getenv("PGPORT")
)

cursor = conn.cursor()

coins = [
    "bitcoin", "ethereum", "dogecoin", "xrp", "shiba-inu", "solana",
    "litecoin", "tron", "bitcoin-cash", "monero", "avalanche-2",
    "usd-coin", "bitcoin-gold", "dash"
]

cursor.execute("""
CREATE TABLE IF NOT EXISTS crypto_prices (
    id SERIAL PRIMARY KEY,
    coin_name TEXT,
    price_usd NUMERIC,
    recorded_at TIMESTAMP
)
""")
conn.commit()

while True:
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={','.join(coins)}&vs_currencies=usd"
    response = requests.get(url)
    data = response.json()

    now = datetime.utcnow()
    for coin in coins:
        price = data.get(coin, {}).get("usd", None)
        if price is not None:
            cursor.execute(
                "INSERT INTO crypto_prices (coin_name, price_usd, recorded_at) VALUES (%s, %s, %s)",
                (coin, price, now)
            )

    conn.commit()
    print(f"[{now}] Prices inserted successfully.")

    time.sleep(300)  # 5 minutes
