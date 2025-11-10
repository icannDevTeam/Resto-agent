import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from datetime import datetime, timedelta
import json
import os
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

def clear_existing_data(conn):
    """Clear existing restaurant and promo data"""
    cursor = conn.cursor()
    cursor.execute("DELETE FROM promos")
    cursor.execute("DELETE FROM restaurants")
    conn.commit()
    cursor.close()
    print("✅ Cleared existing data")

def seed_jakarta_restaurants(conn):
    """Seed database with popular Jakarta restaurants and promos"""
    cursor = conn.cursor()
    
    today = datetime.now().date()
    month_later = today + timedelta(days=30)
    two_months_later = today + timedelta(days=60)
    
    # Popular Jakarta restaurants with realistic data
    restaurants = [
        # SCBD / Senopati Area - High End
        {
            'name': 'SKYE Bar & Restaurant',
            'address': 'BCA Tower, 56th Floor, Grand Indonesia, Jl. MH Thamrin No.1, Jakarta Pusat',
            'lat': -6.1951,
            'lng': 106.8222,
            'cuisine': 'Fine Dining',
            'price': 4,
            'phone': '+62 21 2358 9988',
            'hours': json.dumps({
                "monday": "17:00-01:00",
                "tuesday": "17:00-01:00", 
                "wednesday": "17:00-01:00",
                "thursday": "17:00-01:00",
                "friday": "17:00-02:00",
                "saturday": "17:00-02:00",
                "sunday": "17:00-01:00"
            }),
            'tags': ['rooftop', 'bar', 'nightlife', 'city_view', 'cocktails', 'live_dj'],
            'desc': 'Iconic rooftop bar with stunning Jakarta skyline views, premium cocktails, and international cuisine'
        },
        {
            'name': 'Holycow! Steakhouse Senopati',
            'address': 'Jl. Senopati No.88, Jakarta Selatan',
            'lat': -6.2341,
            'lng': 106.8091,
            'cuisine': 'Steakhouse',
            'price': 3,
            'phone': '+62 21 7278 8432',
            'hours': json.dumps({
                "monday": "11:00-22:00",
                "tuesday": "11:00-22:00",
                "wednesday": "11:00-22:00",
                "thursday": "11:00-22:00",
                "friday": "11:00-23:00",
                "saturday": "11:00-23:00",
                "sunday": "11:00-22:00"
            }),
            'tags': ['steakhouse', 'casual_dining', 'family_friendly', 'american'],
            'desc': 'Popular steakhouse chain known for quality beef at reasonable prices with cozy ambiance'
        },
        {
            'name': 'Cork&Screw Country Club',
            'address': 'Jl. Senopati Raya No.48, Jakarta Selatan',
            'lat': -6.2353,
            'lng': 106.8089,
            'cuisine': 'Western',
            'price': 3,
            'phone': '+62 21 7279 3293',
            'hours': json.dumps({
                "monday": "11:00-00:00",
                "tuesday": "11:00-00:00",
                "wednesday": "11:00-00:00",
                "thursday": "11:00-00:00",
                "friday": "11:00-02:00",
                "saturday": "11:00-02:00",
                "sunday": "11:00-00:00"
            }),
            'tags': ['wine_bar', 'western', 'outdoor_seating', 'romantic', 'live_music'],
            'desc': 'Trendy wine bar and bistro with extensive wine selection and live music on weekends'
        },
        {
            'name': 'Namaaz Dining',
            'address': 'ASHTA District 8, SCBD, Jl. Jenderal Sudirman Kav 52-53, Jakarta Selatan',
            'lat': -6.2253,
            'lng': 106.8096,
            'cuisine': 'Fine Dining',
            'price': 4,
            'phone': '+62 21 2940 3358',
            'hours': json.dumps({
                "tuesday": "18:00-22:00",
                "wednesday": "18:00-22:00",
                "thursday": "18:00-22:00",
                "friday": "18:00-22:00",
                "saturday": "12:00-15:00, 18:00-22:00",
                "sunday": "12:00-15:00"
            }),
            'tags': ['fine_dining', 'tasting_menu', 'modern_cuisine', 'molecular_gastronomy', 'reservations_required'],
            'desc': 'Multi-sensory fine dining experience with innovative molecular gastronomy and theatrical presentations'
        },
        
        # Japanese Restaurants
        {
            'name': 'Sushi Tei Grand Indonesia',
            'address': 'Grand Indonesia Shopping Mall, East Mall 5th Floor, Jl. MH Thamrin, Jakarta Pusat',
            'lat': -6.1951,
            'lng': 106.8222,
            'cuisine': 'Japanese',
            'price': 2,
            'phone': '+62 21 2358 0963',
            'hours': json.dumps({
                "monday": "10:00-22:00",
                "tuesday": "10:00-22:00",
                "wednesday": "10:00-22:00",
                "thursday": "10:00-22:00",
                "friday": "10:00-22:00",
                "saturday": "10:00-22:00",
                "sunday": "10:00-22:00"
            }),
            'tags': ['japanese', 'sushi', 'mall_restaurant', 'family_friendly', 'casual_dining'],
            'desc': 'Popular Japanese chain with fresh sushi, ramen, and extensive menu options'
        },
        {
            'name': 'Kintan Buffet PIK',
            'address': 'Pantai Indah Kapuk, Jl. Pantai Indah Utara 2, Jakarta Utara',
            'lat': -6.1090,
            'lng': 106.7540,
            'cuisine': 'Japanese',
            'price': 3,
            'phone': '+62 21 5088 8899',
            'hours': json.dumps({
                "monday": "11:00-22:00",
                "tuesday": "11:00-22:00",
                "wednesday": "11:00-22:00",
                "thursday": "11:00-22:00",
                "friday": "11:00-23:00",
                "saturday": "11:00-23:00",
                "sunday": "11:00-22:00"
            }),
            'tags': ['japanese', 'yakiniku', 'buffet', 'all_you_can_eat', 'bbq'],
            'desc': 'All-you-can-eat Japanese BBQ buffet with premium meat selection and modern ambiance'
        },
        {
            'name': 'Hanamasa Kelapa Gading',
            'address': 'Mall of Indonesia, Jl. Boulevard Barat Raya, Kelapa Gading, Jakarta Utara',
            'lat': -6.1564,
            'lng': 106.9001,
            'cuisine': 'Japanese',
            'price': 2,
            'phone': '+62 21 4585 8899',
            'hours': json.dumps({
                "monday": "10:00-22:00",
                "tuesday": "10:00-22:00",
                "wednesday": "10:00-22:00",
                "thursday": "10:00-22:00",
                "friday": "10:00-23:00",
                "saturday": "10:00-23:00",
                "sunday": "10:00-22:00"
            }),
            'tags': ['japanese', 'shabu_shabu', 'buffet', 'all_you_can_eat', 'family_friendly'],
            'desc': 'Popular shabu-shabu and yakiniku all-you-can-eat restaurant with fresh ingredients'
        },
        
        # Italian & Pizza
        {
            'name': 'Pizza Marzano Kemang',
            'address': 'Jl. Kemang Raya No.5, Jakarta Selatan',
            'lat': -6.2615,
            'lng': 106.8166,
            'cuisine': 'Italian',
            'price': 3,
            'phone': '+62 21 719 3949',
            'hours': json.dumps({
                "monday": "11:30-22:30",
                "tuesday": "11:30-22:30",
                "wednesday": "11:30-22:30",
                "thursday": "11:30-22:30",
                "friday": "11:30-23:00",
                "saturday": "11:30-23:00",
                "sunday": "11:30-22:30"
            }),
            'tags': ['italian', 'pizza', 'wood_fired', 'wine_bar', 'outdoor_seating'],
            'desc': 'Authentic Italian pizzeria with wood-fired oven, homemade pasta, and extensive wine list'
        },
        {
            'name': 'Pizza e Birra Menteng',
            'address': 'Jl. Cikini Raya No.85, Menteng, Jakarta Pusat',
            'lat': -6.1927,
            'lng': 106.8437,
            'cuisine': 'Italian',
            'price': 2,
            'phone': '+62 21 3190 7708',
            'hours': json.dumps({
                "monday": "11:00-22:00",
                "tuesday": "11:00-22:00",
                "wednesday": "11:00-22:00",
                "thursday": "11:00-22:00",
                "friday": "11:00-23:00",
                "saturday": "11:00-23:00",
                "sunday": "11:00-22:00"
            }),
            'tags': ['italian', 'pizza', 'casual_dining', 'beer', 'affordable'],
            'desc': 'Casual Italian restaurant known for delicious thin-crust pizzas and craft beers'
        },
        
        # Indonesian Restaurants
        {
            'name': 'Warung Tekko Senopati',
            'address': 'Jl. Senopati No.72, Jakarta Selatan',
            'lat': -6.2349,
            'lng': 106.8082,
            'cuisine': 'Indonesian',
            'price': 2,
            'phone': '+62 21 7279 2239',
            'hours': json.dumps({
                "monday": "11:00-22:00",
                "tuesday": "11:00-22:00",
                "wednesday": "11:00-22:00",
                "thursday": "11:00-22:00",
                "friday": "11:00-22:00",
                "saturday": "11:00-22:00",
                "sunday": "11:00-22:00"
            }),
            'tags': ['indonesian', 'traditional', 'outdoor_seating', 'casual_dining', 'nasi_goreng'],
            'desc': 'Popular Indonesian restaurant known for authentic nasi goreng, sate, and traditional dishes'
        },
        {
            'name': 'Bunga Rampai',
            'address': 'Jl. Teuku Cik Ditiro No.35, Menteng, Jakarta Pusat',
            'lat': -6.1940,
            'lng': 106.8309,
            'cuisine': 'Indonesian',
            'price': 3,
            'phone': '+62 21 315 3842',
            'hours': json.dumps({
                "monday": "11:00-22:00",
                "tuesday": "11:00-22:00",
                "wednesday": "11:00-22:00",
                "thursday": "11:00-22:00",
                "friday": "11:00-22:00",
                "saturday": "11:00-22:00",
                "sunday": "11:00-22:00"
            }),
            'tags': ['indonesian', 'traditional', 'garden_seating', 'authentic', 'rijsttafel'],
            'desc': 'Elegant Indonesian restaurant in colonial house with beautiful garden and authentic regional cuisine'
        },
        {
            'name': 'Sate Khas Senayan',
            'address': 'Plaza Senayan, Jl. Asia Afrika, Jakarta Pusat',
            'lat': -6.2254,
            'lng': 106.8000,
            'cuisine': 'Indonesian',
            'price': 2,
            'phone': '+62 21 572 5058',
            'hours': json.dumps({
                "monday": "10:00-22:00",
                "tuesday": "10:00-22:00",
                "wednesday": "10:00-22:00",
                "thursday": "10:00-22:00",
                "friday": "10:00-22:00",
                "saturday": "10:00-22:00",
                "sunday": "10:00-22:00"
            }),
            'tags': ['indonesian', 'sate', 'halal', 'family_friendly', 'traditional'],
            'desc': 'Legendary Indonesian restaurant chain specializing in various types of sate and traditional dishes'
        },
        
        # Korean Restaurants
        {
            'name': 'Magal Korean BBQ PIK',
            'address': 'Jl. Pantai Indah Kapuk Boulevard, Jakarta Utara',
            'lat': -6.1090,
            'lng': 106.7570,
            'cuisine': 'Korean',
            'price': 3,
            'phone': '+62 21 2926 8899',
            'hours': json.dumps({
                "monday": "11:00-23:00",
                "tuesday": "11:00-23:00",
                "wednesday": "11:00-23:00",
                "thursday": "11:00-23:00",
                "friday": "11:00-00:00",
                "saturday": "11:00-00:00",
                "sunday": "11:00-23:00"
            }),
            'tags': ['korean', 'bbq', 'all_you_can_eat', 'kbbq', 'unlimited_banchan'],
            'desc': 'Popular all-you-can-eat Korean BBQ with premium meat selection and authentic banchan'
        },
        
        # Cafes & Brunch
        {
            'name': 'Tanamera Coffee Kemang',
            'address': 'Jl. Kemang Raya No.13A, Jakarta Selatan',
            'lat': -6.2625,
            'lng': 106.8177,
            'cuisine': 'Cafe',
            'price': 2,
            'phone': '+62 21 719 8989',
            'hours': json.dumps({
                "monday": "07:00-22:00",
                "tuesday": "07:00-22:00",
                "wednesday": "07:00-22:00",
                "thursday": "07:00-22:00",
                "friday": "07:00-23:00",
                "saturday": "07:00-23:00",
                "sunday": "07:00-22:00"
            }),
            'tags': ['cafe', 'coffee', 'brunch', 'outdoor_seating', 'laptop_friendly', 'wifi'],
            'desc': 'Cozy Indonesian coffee chain serving specialty coffee, brunch, and light meals'
        },
        {
            'name': 'Benedict Ashta',
            'address': 'Ashta District 8, SCBD, Jakarta Selatan',
            'lat': -6.2258,
            'lng': 106.8098,
            'cuisine': 'Western',
            'price': 3,
            'phone': '+62 21 2940 5588',
            'hours': json.dumps({
                "monday": "07:00-22:00",
                "tuesday": "07:00-22:00",
                "wednesday": "07:00-22:00",
                "thursday": "07:00-22:00",
                "friday": "07:00-23:00",
                "saturday": "07:00-23:00",
                "sunday": "07:00-22:00"
            }),
            'tags': ['brunch', 'breakfast', 'eggs_benedict', 'coffee', 'modern'],
            'desc': 'All-day breakfast and brunch spot famous for eggs benedict and specialty coffee'
        },
        
        # Bars & Nightlife
        {
            'name': 'Colosseum Club Jakarta',
            'address': 'Jl. Kunir No.6, Menteng, Jakarta Pusat',
            'lat': -6.1885,
            'lng': 106.8323,
            'cuisine': 'Nightclub',
            'price': 4,
            'phone': '+62 21 3983 7777',
            'hours': json.dumps({
                "wednesday": "22:00-04:00",
                "thursday": "22:00-04:00",
                "friday": "22:00-05:00",
                "saturday": "22:00-05:00"
            }),
            'tags': ['nightclub', 'bar', 'nightlife', 'dj', 'dancing', 'bottle_service'],
            'desc': 'Premier nightclub with world-class DJs, bottle service, and upscale crowd'
        },
        {
            'name': 'Dragonfly Jakarta',
            'address': 'Jl. Gatot Subroto Kav. 18, Jakarta Selatan',
            'lat': -6.2254,
            'lng': 106.8288,
            'cuisine': 'Lounge',
            'price': 3,
            'phone': '+62 21 5289 8889',
            'hours': json.dumps({
                "monday": "18:00-02:00",
                "tuesday": "18:00-02:00",
                "wednesday": "18:00-02:00",
                "thursday": "18:00-02:00",
                "friday": "18:00-03:00",
                "saturday": "18:00-03:00",
                "sunday": "18:00-02:00"
            }),
            'tags': ['lounge', 'bar', 'cocktails', 'live_music', 'jazz', 'romantic'],
            'desc': 'Sophisticated lounge bar with live jazz music, craft cocktails, and intimate ambiance'
        },
        
        # Fast Casual
        {
            'name': 'The Goods Diner',
            'address': 'Jl. Panglima Polim Raya No.98, Jakarta Selatan',
            'lat': -6.2461,
            'lng': 106.7990,
            'cuisine': 'American',
            'price': 2,
            'phone': '+62 21 7279 5599',
            'hours': json.dumps({
                "monday": "11:00-23:00",
                "tuesday": "11:00-23:00",
                "wednesday": "11:00-23:00",
                "thursday": "11:00-23:00",
                "friday": "11:00-00:00",
                "saturday": "11:00-00:00",
                "sunday": "11:00-23:00"
            }),
            'tags': ['american', 'burgers', 'casual_dining', 'comfort_food', 'milkshakes'],
            'desc': 'American diner serving classic burgers, wings, and comfort food with retro vibes'
        },
    ]
    
    # Insert restaurants and collect IDs
    restaurant_ids = {}
    for resto in restaurants:
        cursor.execute("""
            INSERT INTO restaurants 
            (name, address, latitude, longitude, cuisine_type, price_range, 
             phone, opening_hours, tags, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (
            resto['name'], resto['address'], resto['lat'], resto['lng'],
            resto['cuisine'], resto['price'], resto['phone'], resto['hours'],
            resto['tags'], resto['desc']
        ))
        restaurant_ids[resto['name']] = cursor.fetchone()[0]
    
    print(f"✅ Inserted {len(restaurants)} restaurants")
    
    # Now add LOTS of promos
    promos = [
        # SKYE Bar Promos
        {
            'restaurant': 'SKYE Bar & Restaurant',
            'title': 'Ladies Night Free Flow',
            'desc': 'Free flow cocktails for ladies every Wednesday night from 8pm-12am',
            'days': ['Wednesday'],
            'start': '20:00',
            'end': '00:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'SKYE Bar & Restaurant',
            'title': 'Happy Hour 2-for-1 Cocktails',
            'desc': 'Buy one get one free on selected cocktails and mocktails',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
            'start': '17:00',
            'end': '19:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'SKYE Bar & Restaurant',
            'title': 'Sunday Rooftop Brunch',
            'desc': '20% off Sunday brunch menu with free-flowing prosecco',
            'days': ['Sunday'],
            'start': '11:00',
            'end': '15:00',
            'from': today,
            'until': month_later
        },
        
        # Holycow Promos
        {
            'restaurant': 'Holycow! Steakhouse Senopati',
            'title': 'Lunch Special 30% Off',
            'desc': '30% discount on all steak sets during lunch hours',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '15:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Holycow! Steakhouse Senopati',
            'title': 'Weekend Steak Combo Deal',
            'desc': 'Buy 2 steaks get 1 free dessert and drinks on weekends',
            'days': ['Saturday', 'Sunday'],
            'start': '11:00',
            'end': '22:00',
            'from': today,
            'until': two_months_later
        },
        
        # Cork&Screw Promos
        {
            'restaurant': 'Cork&Screw Country Club',
            'title': 'Wine Wednesday 40% Off',
            'desc': '40% off all bottles of wine every Wednesday',
            'days': ['Wednesday'],
            'start': '17:00',
            'end': '23:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Cork&Screw Country Club',
            'title': 'Live Music Fridays',
            'desc': 'Free entry to live acoustic music every Friday night, no minimum spend',
            'days': ['Friday'],
            'start': '20:00',
            'end': '00:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Cork&Screw Country Club',
            'title': 'Happy Hour Buy 2 Get 1',
            'desc': 'Buy 2 glasses of house wine, get 1 free',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
            'start': '17:00',
            'end': '19:00',
            'from': today,
            'until': month_later
        },
        
        # Sushi Tei Promos
        {
            'restaurant': 'Sushi Tei Grand Indonesia',
            'title': 'All Day 15% Off',
            'desc': '15% discount on all menu items, dine-in only',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'start': '10:00',
            'end': '22:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Sushi Tei Grand Indonesia',
            'title': 'Sushi Platter Special',
            'desc': 'Buy any sushi platter, get miso soup and green tea for free',
            'days': ['Saturday', 'Sunday'],
            'start': '12:00',
            'end': '15:00',
            'from': today,
            'until': two_months_later
        },
        
        # Kintan Buffet Promos
        {
            'restaurant': 'Kintan Buffet PIK',
            'title': 'Birthday Month Free',
            'desc': 'Free buffet for birthday celebrant (minimum 4 people, bring ID)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'start': '11:00',
            'end': '22:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Kintan Buffet PIK',
            'title': 'Weekday Lunch Discount 25%',
            'desc': '25% off lunch buffet Monday to Friday',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '16:00',
            'from': today,
            'until': month_later
        },
        
        # Hanamasa Promos
        {
            'restaurant': 'Hanamasa Kelapa Gading',
            'title': 'Buy 3 Get 1 Free',
            'desc': 'Buy 3 buffet packages, get 1 free (valid for groups)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
            'start': '11:00',
            'end': '22:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Hanamasa Kelapa Gading',
            'title': 'Weekend Premium Upgrade',
            'desc': 'Free upgrade to premium package on Saturday & Sunday lunch',
            'days': ['Saturday', 'Sunday'],
            'start': '11:00',
            'end': '15:00',
            'from': today,
            'until': two_months_later
        },
        
        # Pizza Marzano Promos
        {
            'restaurant': 'Pizza Marzano Kemang',
            'title': 'Pizza Tuesday BOGO',
            'desc': 'Buy one pizza, get one free every Tuesday',
            'days': ['Tuesday'],
            'start': '11:30',
            'end': '22:30',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Pizza Marzano Kemang',
            'title': 'Happy Hour Wine & Pizza',
            'desc': '50% off house wine when you order any pizza',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
            'start': '17:00',
            'end': '19:00',
            'from': today,
            'until': month_later
        },
        
        # Pizza e Birra Promos
        {
            'restaurant': 'Pizza e Birra Menteng',
            'title': 'Student Discount 20%',
            'desc': '20% off total bill for students (show valid student ID)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '22:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Pizza e Birra Menteng',
            'title': 'Family Package Deal',
            'desc': '2 large pizzas + 4 drinks + 1 dessert for only Rp 250k',
            'days': ['Saturday', 'Sunday'],
            'start': '12:00',
            'end': '20:00',
            'from': today,
            'until': month_later
        },
        
        # Warung Tekko Promos
        {
            'restaurant': 'Warung Tekko Senopati',
            'title': 'Nasi Goreng Special',
            'desc': 'Order any nasi goreng, get free iced tea and kerupuk',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '15:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Warung Tekko Senopati',
            'title': 'Sunday Family Feast',
            'desc': '15% off when dining with 4 or more people',
            'days': ['Sunday'],
            'start': '11:00',
            'end': '22:00',
            'from': today,
            'until': month_later
        },
        
        # Bunga Rampai Promos
        {
            'restaurant': 'Bunga Rampai',
            'title': 'Rijsttafel Experience 20% Off',
            'desc': '20% discount on traditional rijsttafel dining experience',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
            'start': '18:00',
            'end': '21:00',
            'from': today,
            'until': month_later
        },
        
        # Sate Khas Senayan Promos
        {
            'restaurant': 'Sate Khas Senayan',
            'title': 'Lunch Set Menu Special',
            'desc': 'Complete lunch set (sate + rice + drink) at special price Rp 65k',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '15:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Sate Khas Senayan',
            'title': 'Weekend Sate Platter',
            'desc': 'Mixed sate platter for 4 people with 10% discount',
            'days': ['Saturday', 'Sunday'],
            'start': '11:00',
            'end': '22:00',
            'from': today,
            'until': month_later
        },
        
        # Magal Korean BBQ Promos
        {
            'restaurant': 'Magal Korean BBQ PIK',
            'title': 'All You Can Eat Weekday Special',
            'desc': 'Weekday lunch buffet at Rp 125k per person (regular Rp 175k)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '16:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Magal Korean BBQ PIK',
            'title': 'Birthday Free Flow Soju',
            'desc': 'Free flow soju for birthday celebrant (minimum 4 people, show ID)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'start': '11:00',
            'end': '23:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Magal Korean BBQ PIK',
            'title': 'Ladies Night Thursday',
            'desc': 'Ladies get 30% off total bill every Thursday night',
            'days': ['Thursday'],
            'start': '18:00',
            'end': '23:00',
            'from': today,
            'until': two_months_later
        },
        
        # Tanamera Coffee Promos
        {
            'restaurant': 'Tanamera Coffee Kemang',
            'title': 'Morning Coffee Deal',
            'desc': 'Any coffee + pastry combo for Rp 45k (save Rp 20k)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '07:00',
            'end': '10:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Tanamera Coffee Kemang',
            'title': 'Work From Cafe Package',
            'desc': 'Free coffee refills when you order brunch menu (11am-4pm)',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '11:00',
            'end': '16:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Tanamera Coffee Kemang',
            'title': 'Weekend Brunch Special',
            'desc': 'All brunch items 20% off on weekends',
            'days': ['Saturday', 'Sunday'],
            'start': '08:00',
            'end': '14:00',
            'from': today,
            'until': two_months_later
        },
        
        # Benedict Promos
        {
            'restaurant': 'Benedict Ashta',
            'title': 'Early Bird Breakfast',
            'desc': '25% off all breakfast items before 9am',
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'start': '07:00',
            'end': '09:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Benedict Ashta',
            'title': 'Bottomless Brunch',
            'desc': 'Unlimited coffee or tea with any eggs benedict order',
            'days': ['Saturday', 'Sunday'],
            'start': '08:00',
            'end': '13:00',
            'from': today,
            'until': two_months_later
        },
        
        # Colosseum Club Promos
        {
            'restaurant': 'Colosseum Club Jakarta',
            'title': 'Ladies Night Free Entry',
            'desc': 'Free entry and 2 free drinks for ladies before 12am',
            'days': ['Wednesday', 'Friday'],
            'start': '22:00',
            'end': '00:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Colosseum Club Jakarta',
            'title': 'Early Bird Table Package',
            'desc': 'Book table before 11pm, get 1 free bottle (minimum 2 bottles)',
            'days': ['Friday', 'Saturday'],
            'start': '22:00',
            'end': '23:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Colosseum Club Jakarta',
            'title': 'Thursday Industry Night',
            'desc': 'F&B industry workers get free entry and 30% off bottles (show work ID)',
            'days': ['Thursday'],
            'start': '22:00',
            'end': '04:00',
            'from': today,
            'until': two_months_later
        },
        
        # Dragonfly Promos
        {
            'restaurant': 'Dragonfly Jakarta',
            'title': 'Jazz Night Happy Hour',
            'desc': '2-for-1 cocktails during live jazz performances',
            'days': ['Wednesday', 'Friday', 'Saturday'],
            'start': '20:00',
            'end': '22:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'Dragonfly Jakarta',
            'title': 'Sunday Chill Vibes',
            'desc': 'No cover charge on Sundays, plus 20% off food menu',
            'days': ['Sunday'],
            'start': '18:00',
            'end': '23:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'Dragonfly Jakarta',
            'title': 'Whiskey Wednesday',
            'desc': '40% off premium whiskey selection every Wednesday',
            'days': ['Wednesday'],
            'start': '18:00',
            'end': '02:00',
            'from': today,
            'until': two_months_later
        },
        
        # The Goods Diner Promos
        {
            'restaurant': 'The Goods Diner',
            'title': 'Burger Monday BOGO',
            'desc': 'Buy one burger, get one free every Monday',
            'days': ['Monday'],
            'start': '11:00',
            'end': '23:00',
            'from': today,
            'until': two_months_later
        },
        {
            'restaurant': 'The Goods Diner',
            'title': 'Wings Wednesday',
            'desc': 'All-you-can-eat wings for Rp 99k per person',
            'days': ['Wednesday'],
            'start': '17:00',
            'end': '22:00',
            'from': today,
            'until': month_later
        },
        {
            'restaurant': 'The Goods Diner',
            'title': 'Friday Feast Combo',
            'desc': 'Burger + fries + milkshake combo for Rp 85k (save 30%)',
            'days': ['Friday', 'Saturday', 'Sunday'],
            'start': '12:00',
            'end': '23:00',
            'from': today,
            'until': two_months_later
        },
        
        # Namaaz Dining Promos (Exclusive)
        {
            'restaurant': 'Namaaz Dining',
            'title': 'Midweek Tasting Menu',
            'desc': 'Special 7-course tasting menu at Rp 1.2M (regular Rp 1.8M)',
            'days': ['Tuesday', 'Wednesday', 'Thursday'],
            'start': '18:00',
            'end': '21:00',
            'from': today,
            'until': month_later
        }
    ]
    
    # Insert promos
    promo_count = 0
    for promo in promos:
        restaurant_id = restaurant_ids[promo['restaurant']]
        
        cursor.execute("""
            INSERT INTO promos 
            (restaurant_id, title, description, valid_days, start_time, end_time, 
             valid_from, valid_until)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            restaurant_id, promo['title'], promo['desc'], promo['days'],
            promo['start'], promo['end'], promo['from'], promo['until']
        ))
        promo_count += 1
    
    conn.commit()
    cursor.close()
    print(f"✅ Inserted {promo_count} promotions")

def main():
    """Main function to run the seeder"""
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        print("🚀 Starting Jakarta restaurant and promo seeder...")
        
        # Clear existing data
        clear_existing_data(conn)
        
        # Seed restaurants and promos
        seed_jakarta_restaurants(conn)
        
        print("✅ Seeding completed successfully!")
        print("📊 Database now contains popular Jakarta restaurants with current promotions")
        
    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if conn:
            conn.close()
            print("🔌 Database connection closed")

if __name__ == "__main__":
    main()