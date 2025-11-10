"""
Mock Google Places API for testing purposes
This provides sample restaurant data while we fix the API configuration
"""

import os
from typing import List, Dict, Optional, Any
from dotenv import load_dotenv

load_dotenv()

# Sample restaurant data for testing
SAMPLE_RESTAURANTS = [
    {
        'place_id': 'mock_1',
        'name': 'Mama Rosa Italian Kitchen',
        'address': '123 Culinary Street, Jakarta, Indonesia',
        'rating': 4.5,
        'user_ratings_total': 245,
        'price_level': 2,
        'types': ['italian_restaurant', 'restaurant'],
        'business_status': 'OPERATIONAL',
        'latitude': -6.2088,
        'longitude': 106.8456,
        'open_now': True,
        'opening_hours': ['Monday: 11:00 AM – 10:00 PM', 'Tuesday: 11:00 AM – 10:00 PM'],
        'photos': ['https://example.com/photo1.jpg'],
        'cuisine_types': ['Italian', 'Restaurant'],
        'distance_km': 1.2
    },
    {
        'place_id': 'mock_2',
        'name': 'Sushi Zen',
        'address': '456 Food Avenue, Jakarta, Indonesia',
        'rating': 4.7,
        'user_ratings_total': 189,
        'price_level': 3,
        'types': ['sushi_restaurant', 'japanese_restaurant'],
        'business_status': 'OPERATIONAL',
        'latitude': -6.2149,
        'longitude': 106.8495,
        'open_now': True,
        'opening_hours': ['Monday: 5:00 PM – 11:00 PM', 'Tuesday: 5:00 PM – 11:00 PM'],
        'photos': ['https://example.com/sushi.jpg'],
        'cuisine_types': ['Sushi', 'Japanese'],
        'distance_km': 0.8
    },
    {
        'place_id': 'mock_3',
        'name': 'The Coffee Bean',
        'address': '789 Café Corner, Jakarta, Indonesia',
        'rating': 4.2,
        'user_ratings_total': 156,
        'price_level': 1,
        'types': ['cafe', 'restaurant'],
        'business_status': 'OPERATIONAL',
        'latitude': -6.1944,
        'longitude': 106.8229,
        'open_now': True,
        'opening_hours': ['Monday: 6:00 AM – 10:00 PM', 'Tuesday: 6:00 AM – 10:00 PM'],
        'photos': ['https://example.com/coffee.jpg'],
        'cuisine_types': ['Cafe', 'Coffee'],
        'distance_km': 2.1
    },
    {
        'place_id': 'mock_4',
        'name': 'Spice Garden Indian Cuisine',
        'address': '321 Spice Street, Jakarta, Indonesia',
        'rating': 4.4,
        'user_ratings_total': 203,
        'price_level': 2,
        'types': ['indian_restaurant', 'restaurant'],
        'business_status': 'OPERATIONAL',
        'latitude': -6.2333,
        'longitude': 106.8167,
        'open_now': False,
        'opening_hours': ['Monday: 12:00 PM – 10:00 PM', 'Tuesday: 12:00 PM – 10:00 PM'],
        'photos': ['https://example.com/indian.jpg'],
        'cuisine_types': ['Indian', 'Restaurant'],
        'distance_km': 3.5
    },
    {
        'place_id': 'mock_5',
        'name': 'Dragon Palace Chinese Restaurant',
        'address': '654 Dragon Road, Jakarta, Indonesia',
        'rating': 4.1,
        'user_ratings_total': 178,
        'price_level': 2,
        'types': ['chinese_restaurant', 'restaurant'],
        'business_status': 'OPERATIONAL',
        'latitude': -6.1750,
        'longitude': 106.8650,
        'open_now': True,
        'opening_hours': ['Monday: 11:00 AM – 11:00 PM', 'Tuesday: 11:00 AM – 11:00 PM'],
        'photos': ['https://example.com/chinese.jpg'],
        'cuisine_types': ['Chinese', 'Restaurant'],
        'distance_km': 1.9
    }
]

def search_restaurants(query: str, location: Optional[Dict[str, float]] = None, radius_meters: int = 5000, max_results: int = 20) -> List[Dict[str, Any]]:
    """
    Mock search for restaurants - returns sample data filtered by query
    """
    print(f"🔥 MOCK API: Searching for '{query}' (This is sample data while we fix Google Places API)")
    
    # Simple keyword matching
    query_lower = query.lower()
    filtered_restaurants = []
    
    for restaurant in SAMPLE_RESTAURANTS:
        # Check if query matches restaurant name or cuisine types
        matches = False
        
        # Check name match
        if any(word in restaurant['name'].lower() for word in query_lower.split()):
            matches = True
            
        # Check cuisine type match
        if any(cuisine.lower() in query_lower for cuisine in restaurant['cuisine_types']):
            matches = True
            
        # Check specific cuisine keywords
        cuisine_keywords = {
            'italian': ['Italian'],
            'sushi': ['Sushi', 'Japanese'], 
            'japanese': ['Japanese', 'Sushi'],
            'coffee': ['Coffee', 'Cafe'],
            'cafe': ['Cafe', 'Coffee'],
            'indian': ['Indian'],
            'chinese': ['Chinese']
        }
        
        for keyword, cuisines in cuisine_keywords.items():
            if keyword in query_lower:
                if any(cuisine in restaurant['cuisine_types'] for cuisine in cuisines):
                    matches = True
                    break
        
        if matches:
            filtered_restaurants.append(restaurant.copy())
    
    # If no specific matches, return all restaurants for general queries
    if not filtered_restaurants and any(word in query_lower for word in ['restaurant', 'food', 'eat', 'dining']):
        filtered_restaurants = SAMPLE_RESTAURANTS.copy()
    
    # Sort by rating (highest first)
    filtered_restaurants.sort(key=lambda x: x['rating'], reverse=True)
    
    # Limit results
    results = filtered_restaurants[:max_results]
    
    print(f"🔥 MOCK API: Found {len(results)} restaurants")
    return results

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates using Haversine formula"""
    import math
    
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def get_place_details(place_id: str) -> Optional[Dict]:
    """Get detailed information about a specific place"""
    for restaurant in SAMPLE_RESTAURANTS:
        if restaurant['place_id'] == place_id:
            return restaurant.copy()
    return None

# Test function
def test_search():
    """Test the mock search functionality"""
    print("=== Testing Mock Google Places API ===")
    
    test_queries = ["Italian restaurants", "coffee", "sushi", "restaurants"]
    
    for query in test_queries:
        print(f"\n--- Searching for: {query} ---")
        results = search_restaurants(query, max_results=3)
        for i, restaurant in enumerate(results, 1):
            print(f"{i}. {restaurant['name']} - {restaurant['rating']}/5 - {restaurant['address']}")

if __name__ == "__main__":
    test_search()