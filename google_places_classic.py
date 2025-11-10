"""
Google Places API integration using the classic/legacy API
This uses the more widely supported Places Web API
"""

import os
import requests
from typing import List, Dict, Optional, Any
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv('GOOGLE_PLACES_API_KEY')

def search_restaurants(query: str, location: Optional[Dict[str, float]] = None, radius_meters: int = 5000, max_results: int = 20) -> List[Dict[str, Any]]:
    """
    Search for restaurants using Google Places Text Search API (Classic)
    """
    if not GOOGLE_API_KEY:
        print("No Google Places API key found")
        return []
    
    # Use the classic Google Places Text Search API
    base_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    
    # Prepare parameters
    params = {
        'query': query,
        'key': GOOGLE_API_KEY,
        'type': 'restaurant'
    }
    
    # Add location if provided
    if location:
        params['location'] = f"{location['latitude']},{location['longitude']}"
        params['radius'] = min(radius_meters, 50000)  # API max is 50km
    
    try:
        print(f"Searching Google Places for: {query}")
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        print(f"Google Places API status: {data.get('status')}")
        
        if data.get('status') != 'OK':
            error_msg = data.get('error_message', 'Unknown error')
            print(f"Google Places API error: {data.get('status')} - {error_msg}")
            return []
        
        if 'results' not in data:
            print("No results found in API response")
            return []
        
        restaurants = []
        results = data['results'][:max_results]
        print(f"Processing {len(results)} places from Google Places API")
        
        for place in results:
            try:
                parsed_place = parse_classic_place_data(place, location)
                if parsed_place:
                    restaurants.append(parsed_place)
            except Exception as e:
                print(f"Error parsing place data: {e}")
                continue
        
        print(f"Successfully parsed {len(restaurants)} restaurants")
        return restaurants
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching from Google Places API: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error in search_restaurants: {e}")
        return []

def parse_classic_place_data(place: Dict, user_location: Optional[Dict[str, float]] = None) -> Optional[Dict[str, Any]]:
    """
    Parse place data from Google Places Classic API response
    """
    try:
        # Basic information
        restaurant = {
            'place_id': place.get('place_id', ''),
            'name': place.get('name', 'Unknown Restaurant'),
            'address': place.get('formatted_address', ''),
            'rating': place.get('rating', 0),
            'user_ratings_total': place.get('user_ratings_total', 0),
            'price_level': place.get('price_level', 0),
            'types': place.get('types', []),
            'business_status': place.get('business_status', 'UNKNOWN')
        }
        
        # Location
        geometry = place.get('geometry', {})
        location = geometry.get('location', {})
        restaurant['latitude'] = location.get('lat', 0)
        restaurant['longitude'] = location.get('lng', 0)
        
        # Calculate distance if user location provided
        if user_location and restaurant['latitude'] and restaurant['longitude']:
            distance = calculate_distance(
                user_location['latitude'], user_location['longitude'],
                restaurant['latitude'], restaurant['longitude']
            )
            restaurant['distance_km'] = round(distance, 2)
        
        # Opening hours
        opening_hours = place.get('opening_hours', {})
        restaurant['open_now'] = opening_hours.get('open_now', False)
        restaurant['opening_hours'] = opening_hours.get('weekday_text', [])
        
        # Photos
        photos = place.get('photos', [])
        restaurant['photos'] = []
        if photos:
            # Get first photo reference
            photo_ref = photos[0].get('photo_reference', '')
            if photo_ref:
                restaurant['photos'] = [f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=400&photoreference={photo_ref}&key={GOOGLE_API_KEY}"]
        
        # Extract cuisine types from types
        cuisine_types = []
        restaurant_types = place.get('types', [])
        cuisine_map = {
            'restaurant': 'Restaurant',
            'food': 'Food',
            'meal_takeaway': 'Takeaway',
            'meal_delivery': 'Delivery',
            'cafe': 'Cafe',
            'bakery': 'Bakery',
            'bar': 'Bar',
            'night_club': 'Nightclub',
            'chinese_restaurant': 'Chinese',
            'japanese_restaurant': 'Japanese',
            'korean_restaurant': 'Korean',
            'italian_restaurant': 'Italian',
            'mexican_restaurant': 'Mexican',
            'thai_restaurant': 'Thai',
            'indian_restaurant': 'Indian',
            'french_restaurant': 'French',
            'american_restaurant': 'American',
            'pizza': 'Pizza',
            'seafood_restaurant': 'Seafood',
            'steak_house': 'Steakhouse',
            'sushi_restaurant': 'Sushi',
            'vegetarian_restaurant': 'Vegetarian',
            'fast_food_restaurant': 'Fast Food'
        }
        
        for place_type in restaurant_types:
            if place_type in cuisine_map:
                cuisine_types.append(cuisine_map[place_type])
        
        restaurant['cuisine_types'] = cuisine_types if cuisine_types else ['Restaurant']
        
        return restaurant
        
    except Exception as e:
        print(f"Error parsing place data: {e}")
        return None

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two coordinates using Haversine formula
    Returns distance in kilometers
    """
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
    """
    Get detailed information about a specific place using Place Details API
    """
    if not GOOGLE_API_KEY:
        return None
    
    base_url = "https://maps.googleapis.com/maps/api/place/details/json"
    
    params = {
        'place_id': place_id,
        'key': GOOGLE_API_KEY,
        'fields': 'name,formatted_address,formatted_phone_number,website,opening_hours,rating,user_ratings_total,price_level,reviews,photos'
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == 'OK':
            return data.get('result', {})
        else:
            print(f"Place Details API error: {data.get('status')}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching place details: {e}")
        return None

# Test function
def test_search():
    """Test the Google Places search functionality"""
    results = search_restaurants("Italian restaurants", max_results=5)
    print(f"Found {len(results)} restaurants:")
    for i, restaurant in enumerate(results, 1):
        print(f"{i}. {restaurant['name']} - {restaurant['rating']}/5 - {restaurant['address']}")

if __name__ == "__main__":
    test_search()