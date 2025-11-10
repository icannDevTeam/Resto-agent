import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'user': os.getenv('DB_USER', 'culinary_user'),
    'password': os.getenv('DB_PASSWORD'),
    'database': os.getenv('DB_NAME', 'culinary_db')
}

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# Test query: Get all restaurants
cursor.execute("SELECT name, cuisine_type, price_range FROM restaurants;")
restaurants = cursor.fetchall()

print("🍽️  Restaurants in database:")
for resto in restaurants:
    print(f"  - {resto[0]} ({resto[1]}) - {'$' * resto[2]}")

# Test query: Get all promos
cursor.execute("""
    SELECT r.name, p.title, p.valid_days 
    FROM promos p 
    JOIN restaurants r ON p.restaurant_id = r.id;
""")
promos = cursor.fetchall()

print("\n🎉 Active promos:")
for promo in promos:
    print(f"  - {promo[0]}: {promo[1]} ({', '.join(promo[2])})")

cursor.close()
conn.close()