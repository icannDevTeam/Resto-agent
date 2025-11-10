import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

# Database connection parameters
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'user': os.getenv('DB_USER', 'culinary_user'),
    'password': os.getenv('DB_PASSWORD'),
    'database': os.getenv('DB_NAME', 'culinary_db')
}

def create_tables(conn):
    """Create the restaurants and promos tables"""
    cursor = conn.cursor()
    
    # Enable pgvector extension
    cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    
    # Create restaurants table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS restaurants (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            latitude DECIMAL(10, 8) NOT NULL,
            longitude DECIMAL(11, 8) NOT NULL,
            cuisine_type TEXT NOT NULL,
            price_range INTEGER CHECK (price_range >= 1 AND price_range <= 4),
            phone TEXT,
            opening_hours JSONB,
            tags TEXT[],
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Create promos table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS promos (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            restaurant_id UUID REFERENCES restaurants(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            description TEXT,
            valid_days TEXT[],
            start_time TIME,
            end_time TIME,
            valid_from DATE,
            valid_until DATE,
            discount_percentage INTEGER,
            discount_amount DECIMAL(10, 2),
            min_order_amount DECIMAL(10, 2),
            max_discount_amount DECIMAL(10, 2),
            promo_code TEXT,
            terms_conditions TEXT,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    conn.commit()
    cursor.close()

def insert_sample_data(conn):
    """Insert sample restaurants and promos"""
    cursor = conn.cursor()
    
    # Sample restaurants
    restaurants = [
        {
            'name': 'Mama\'s Italian Kitchen',
            'address': '123 Main St, Downtown',
            'latitude': 40.7128,
            'longitude': -74.0060,
            'cuisine_type': 'Italian',
            'price_range': 2,
            'phone': '(555) 123-4567',
            'opening_hours': '{"monday": "11:00-22:00", "tuesday": "11:00-22:00", "wednesday": "11:00-22:00", "thursday": "11:00-22:00", "friday": "11:00-23:00", "saturday": "11:00-23:00", "sunday": "12:00-21:00"}',
            'tags': ['family-friendly', 'romantic', 'pasta'],
            'description': 'Authentic Italian cuisine with homemade pasta and wood-fired pizzas'
        },
        {
            'name': 'Sakura Sushi',
            'address': '456 Oak Ave, Midtown',
            'latitude': 40.7589,
            'longitude': -73.9851,
            'cuisine_type': 'Japanese',
            'price_range': 3,
            'phone': '(555) 987-6543',
            'opening_hours': '{"monday": "17:00-22:00", "tuesday": "17:00-22:00", "wednesday": "17:00-22:00", "thursday": "17:00-22:00", "friday": "17:00-23:00", "saturday": "17:00-23:00", "sunday": "closed"}',
            'tags': ['sushi', 'fresh-fish', 'sake'],
            'description': 'Premium sushi restaurant with fresh daily catches and extensive sake selection'
        },
        {
            'name': 'The Burger Joint',
            'address': '789 Pine St, Uptown',
            'latitude': 40.7831,
            'longitude': -73.9712,
            'cuisine_type': 'American',
            'price_range': 1,
            'phone': '(555) 456-7890',
            'opening_hours': '{"monday": "11:00-21:00", "tuesday": "11:00-21:00", "wednesday": "11:00-21:00", "thursday": "11:00-21:00", "friday": "11:00-22:00", "saturday": "11:00-22:00", "sunday": "12:00-20:00"}',
            'tags': ['burgers', 'casual', 'family-friendly'],
            'description': 'Gourmet burgers made with locally sourced ingredients'
        }
    ]
    
    restaurant_ids = []
    for restaurant in restaurants:
        cursor.execute("""
            INSERT INTO restaurants 
            (name, address, latitude, longitude, cuisine_type, price_range, phone, opening_hours, tags, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (
            restaurant['name'], restaurant['address'], restaurant['latitude'], 
            restaurant['longitude'], restaurant['cuisine_type'], restaurant['price_range'],
            restaurant['phone'], restaurant['opening_hours'], restaurant['tags'],
            restaurant['description']
        ))
        restaurant_ids.append(cursor.fetchone()[0])
    
    # Sample promos
    promos = [
        {
            'restaurant_id': restaurant_ids[0],  # Mama's Italian Kitchen
            'title': 'Happy Hour Pizza Special',
            'description': 'Buy one pizza, get second 50% off',
            'valid_days': ['monday', 'tuesday', 'wednesday', 'thursday'],
            'start_time': '15:00',
            'end_time': '18:00',
            'valid_from': datetime.now().date(),
            'valid_until': datetime.now().date() + timedelta(days=30),
            'discount_percentage': 50,
            'min_order_amount': 25.00,
            'terms_conditions': 'Valid on dine-in only. Cannot be combined with other offers.'
        },
        {
            'restaurant_id': restaurant_ids[1],  # Sakura Sushi
            'title': 'Weekend Sushi Special',
            'description': 'Chef\'s choice 6-piece sushi selection',
            'valid_days': ['friday', 'saturday'],
            'start_time': '19:00',
            'end_time': '21:00',
            'valid_from': datetime.now().date(),
            'valid_until': datetime.now().date() + timedelta(days=60),
            'discount_amount': 15.00,
            'min_order_amount': 50.00,
            'terms_conditions': 'Reservation recommended. Limited availability.'
        }
    ]
    
    for promo in promos:
        cursor.execute("""
            INSERT INTO promos 
            (restaurant_id, title, description, valid_days, start_time, end_time, 
             valid_from, valid_until, discount_percentage, discount_amount, 
             min_order_amount, terms_conditions)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            promo['restaurant_id'], promo['title'], promo['description'],
            promo['valid_days'], promo['start_time'], promo['end_time'],
            promo['valid_from'], promo['valid_until'], 
            promo.get('discount_percentage'), promo.get('discount_amount'),
            promo.get('min_order_amount'), promo['terms_conditions']
        ))
    
    conn.commit()
    cursor.close()

def main():
    """Main function to initialize the database"""
    try:
        # Connect to PostgreSQL server
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database']
        )
        
        print("Connected to database successfully!")
        
        # Create tables
        print("Creating tables...")
        create_tables(conn)
        print("Tables created successfully!")
        
        # Insert sample data
        print("Inserting sample data...")
        insert_sample_data(conn)
        print("Sample data inserted successfully!")
        
        # Verify data
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM restaurants;")
        restaurant_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM promos;")
        promo_count = cursor.fetchone()[0]
        cursor.close()
        
        print(f"Database initialized with {restaurant_count} restaurants and {promo_count} promos.")
        
        conn.close()
        
    except psycopg2.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()