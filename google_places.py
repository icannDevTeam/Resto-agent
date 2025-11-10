import os
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
import json

load_dotenv()

GOOGLE_API_KEY = os.getenv('GOOGLE_PLACES_API_KEY')
PLACES_API_URL = "https://places.googleapis.com/v1/places:searchText"
PLACE_DETAILS_URL = "https://places.googleapis.com/v1/places"

def search_restaurants(
    query: str = "restaurants",
    location: Optional[Dict[str, float]] = None,
    radius_meters: int = 5000,
    max_results: int = 20
) -> List[Dict]:
    """
    Search for restaurants using Google Places API (New)
    
    Args:
        query: Search query (e.g., "Italian restaurants", "sushi")
        location: Dict with 'latitude' and 'longitude'
        radius_meters: Search radius in meters (default 5km)
        max_results: Maximum number of results to return
    
    Returns:
        List of restaurant dictionaries
    """
    headers = {
        'Content-Type': 'application/json',
        'X-Goog-Api-Key': GOOGLE_API_KEY,
        'X-Goog-FieldMask': 'places.id,places.displayName,places.formattedAddress,places.location,places.rating,places.userRatingCount,places.priceLevel,places.types,places.nationalPhoneNumber,places.internationalPhoneNumber,places.websiteUri,places.regularOpeningHours,places.currentOpeningHours,places.businessStatus'
    }
    
    body = {
        "textQuery": query,
        "maxResultCount": max_results
    }
    
    # Add location bias if provided
    if location:
        body["locationBias"] = {
            "circle": {
                "center": {
                    "latitude": location['latitude'],
                    "longitude": location['longitude']
                },
                "radius": radius_meters
            }
        }
    
    try:
        response = requests.post(PLACES_API_URL, headers=headers, json=body)
        response.raise_for_status()
        data = response.json()
        
        restaurants = []
        if 'places' in data:
            for place in data['places']:
                restaurant = parse_place_data(place)
                restaurants.append(restaurant)
        
        return restaurants
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching from Google Places API: {e}")
        return []

def get_place_details(place_id: str) -> Optional[Dict]:
    """
    Get detailed information about a specific place
    """
    headers = {
        'Content-Type': 'application/json',
        'X-Goog-Api-Key': GOOGLE_API_KEY,
        'X-Goog-FieldMask': 'id,displayName,formattedAddress,location,rating,userRatingCount,priceLevel,types,nationalPhoneNumber,internationalPhoneNumber,websiteUri,regularOpeningHours,currentOpeningHours,businessStatus,reviews,photos'
    }
    
    try:
        url = f"{PLACE_DETAILS_URL}/{place_id}"
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        place = response.json()
        
        return parse_place_data(place)
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching place details: {e}")
        return None

def get_restaurant_reviews(place_id: str, include_photos: bool = False) -> Optional[Dict]:
    """
    Get detailed reviews and ratings for a specific restaurant
    
    Args:
        place_id: Google Places ID for the restaurant
        include_photos: Whether to include restaurant photos
        
    Returns:
        Dict containing restaurant info, structured reviews, and optionally photos
    """
    if not GOOGLE_API_KEY:
        print("No Google Places API key found")
        return None
    
    headers = {
        'Content-Type': 'application/json',
        'X-Goog-Api-Key': GOOGLE_API_KEY,
        'X-Goog-FieldMask': 'id,displayName,formattedAddress,rating,userRatingCount,priceLevel,reviews,photos,types,businessStatus,regularOpeningHours'
    }
    
    try:
        url = f"{PLACE_DETAILS_URL}/{place_id}"
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return None
            
        # Structure the response nicely
        restaurant_info = {
            'name': data.get('displayName', {}).get('text', 'Unknown Restaurant'),
            'address': data.get('formattedAddress', 'Address not available'),
            'rating': data.get('rating', 0),
            'total_ratings': data.get('userRatingCount', 0),
            'price_level': data.get('priceLevel', 'Not specified'),
            'business_status': data.get('businessStatus', 'UNKNOWN'),
            'types': data.get('types', []),
            'reviews': [],
            'photos': []
        }
        
        # Process reviews
        reviews = data.get('reviews', [])
        for review in reviews:
            processed_review = {
                'author_name': review.get('authorAttribution', {}).get('displayName', 'Anonymous'),
                'rating': review.get('rating', 0),
                'text': review.get('text', {}).get('text', 'No review text'),
                'time': review.get('publishTime', 'Unknown date'),
                'relative_time': review.get('relativePublishTimeDescription', 'Unknown time ago')
            }
            restaurant_info['reviews'].append(processed_review)
        
        # Process photos if requested
        if include_photos:
            photos = data.get('photos', [])
            for photo in photos[:6]:  # Limit to 6 photos
                photo_info = {
                    'name': photo.get('name', ''),
                    'width': photo.get('widthPx', 400),
                    'height': photo.get('heightPx', 400),
                    'photo_url': get_photo_url(photo.get('name', ''), max_width=600),
                    'thumbnail_url': get_photo_url(photo.get('name', ''), max_width=200)
                }
                restaurant_info['photos'].append(photo_info)
        
        return restaurant_info
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching restaurant reviews: {e}")
        return None

def get_photo_url(photo_name: str, max_width: int = 400, max_height: int = 400) -> str:
    """
    Generate Google Places Photo URL
    
    Args:
        photo_name: Photo reference from Places API
        max_width: Maximum width in pixels
        max_height: Maximum height in pixels
        
    Returns:
        Complete photo URL
    """
    if not photo_name or not GOOGLE_API_KEY:
        return ""
    
    base_url = "https://places.googleapis.com/v1"
    return f"{base_url}/{photo_name}/media?maxWidthPx={max_width}&maxHeightPx={max_height}&key={GOOGLE_API_KEY}"

def get_restaurant_photos(place_id: str, max_photos: int = 10) -> Optional[List[Dict]]:
    """
    Get restaurant photos specifically
    
    Args:
        place_id: Google Places ID for the restaurant
        max_photos: Maximum number of photos to retrieve
        
    Returns:
        List of photo information dictionaries
    """
    if not GOOGLE_API_KEY:
        print("No Google Places API key found")
        return None
    
    headers = {
        'Content-Type': 'application/json',
        'X-Goog-Api-Key': GOOGLE_API_KEY,
        'X-Goog-FieldMask': 'photos,displayName'
    }
    
    try:
        url = f"{PLACE_DETAILS_URL}/{place_id}"
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return None
        
        photos = []
        restaurant_name = data.get('displayName', {}).get('text', 'Unknown Restaurant')
        
        for i, photo in enumerate(data.get('photos', [])[:max_photos]):
            photo_info = {
                'id': i + 1,
                'name': photo.get('name', ''),
                'width': photo.get('widthPx', 400),
                'height': photo.get('heightPx', 400),
                'photo_url': get_photo_url(photo.get('name', ''), max_width=600),
                'thumbnail_url': get_photo_url(photo.get('name', ''), max_width=200),
                'restaurant_name': restaurant_name
            }
            photos.append(photo_info)
        
        return photos
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching restaurant photos: {e}")
        return None

def search_restaurant_by_name(name: str, location: Optional[Dict[str, float]] = None) -> Optional[str]:
    """
    Search for a restaurant by name and return its place_id for detailed reviews
    
    Args:
        name: Restaurant name to search for
        location: Optional location dict with latitude/longitude
        
    Returns:
        place_id of the first matching restaurant, or None if not found
    """
    restaurants = search_restaurants(name, location=location, max_results=5)
    
    if restaurants:
        # Return the place_id of the first result
        return restaurants[0].get('google_place_id')
    
    return None

def parse_place_data(place: Dict) -> Dict:
    """
    Parse Google Places API response into a standardized format
    """
    # Extract location
    location = place.get('location', {})
    
    # Extract price level (convert to 1-4 scale)
    price_level_map = {
        'PRICE_LEVEL_FREE': 1,
        'PRICE_LEVEL_INEXPENSIVE': 1,
        'PRICE_LEVEL_MODERATE': 2,
        'PRICE_LEVEL_EXPENSIVE': 3,
        'PRICE_LEVEL_VERY_EXPENSIVE': 4
    }
    price_level = price_level_map.get(place.get('priceLevel', 'PRICE_LEVEL_MODERATE'), 2)
    
    # Extract opening hours
    opening_hours = None
    if 'regularOpeningHours' in place:
        hours_data = place['regularOpeningHours']
        if 'weekdayDescriptions' in hours_data:
            opening_hours = hours_data['weekdayDescriptions']
    
    # Determine cuisine type from place types
    types = place.get('types', [])
    cuisine_type = extract_cuisine_type(types)
    
    # Extract tags from types
    tags = extract_tags(types)
    
    # Build standardized restaurant object
    restaurant = {
        'google_place_id': place.get('id'),
        'name': place.get('displayName', {}).get('text', 'Unknown'),
        'address': place.get('formattedAddress', ''),
        'latitude': location.get('latitude'),
        'longitude': location.get('longitude'),
        'cuisine_type': cuisine_type,
        'price_range': price_level,
        'phone': place.get('nationalPhoneNumber') or place.get('internationalPhoneNumber'),
        'website': place.get('websiteUri'),
        'rating': place.get('rating'),
        'user_ratings_total': place.get('userRatingCount', 0),
        'opening_hours': opening_hours,
        'tags': tags,
        'business_status': place.get('businessStatus', 'OPERATIONAL'),
        'types': types
    }
    
    # Add reviews if available
    if 'reviews' in place:
        restaurant['reviews'] = parse_reviews(place['reviews'])
    
    return restaurant

def parse_reviews(reviews: List[Dict]) -> List[Dict]:
    """Parse Google reviews into simplified format"""
    parsed_reviews = []
    for review in reviews[:5]:  # Limit to top 5 reviews
        parsed_reviews.append({
            'author': review.get('authorAttribution', {}).get('displayName', 'Anonymous'),
            'rating': review.get('rating', 0),
            'text': review.get('text', {}).get('text', ''),
            'time': review.get('relativePublishTimeDescription', '')
        })
    return parsed_reviews

def extract_cuisine_type(types: List[str]) -> str:
    """
    Extract cuisine type from Google place types
    """
    cuisine_map = {
        'italian_restaurant': 'Italian',
        'japanese_restaurant': 'Japanese',
        'chinese_restaurant': 'Chinese',
        'indian_restaurant': 'Indian',
        'french_restaurant': 'French',
        'mexican_restaurant': 'Mexican',
        'thai_restaurant': 'Thai',
        'american_restaurant': 'American',
        'seafood_restaurant': 'Seafood',
        'steak_house': 'Steakhouse',
        'sushi_restaurant': 'Japanese',
        'pizza_restaurant': 'Italian',
        'hamburger_restaurant': 'American',
        'fast_food_restaurant': 'Fast Food',
        'indonesian_restaurant': 'Indonesian',
        'korean_restaurant': 'Korean',
        'vietnamese_restaurant': 'Vietnamese'
    }
    
    for place_type in types:
        if place_type in cuisine_map:
            return cuisine_map[place_type]
    
    # Check if it's a restaurant at all
    if 'restaurant' in types or 'food' in types:
        return 'Restaurant'
    
    return 'Other'

def extract_tags(types: List[str]) -> List[str]:
    """
    Extract useful tags from Google place types
    """
    tag_map = {
        'meal_takeaway': 'takeaway',
        'meal_delivery': 'delivery',
        'bar': 'bar',
        'cafe': 'cafe',
        'bakery': 'bakery',
        'night_club': 'nightlife',
        'liquor_store': 'alcohol',
        'parking': 'parking_available',
        'wheelchair_accessible_entrance': 'wheelchair_accessible',
        'outdoor_seating': 'outdoor_seating',
        'reservable': 'reservations',
        'serves_breakfast': 'breakfast',
        'serves_lunch': 'lunch',
        'serves_dinner': 'dinner',
        'serves_vegetarian_food': 'vegetarian',
        'serves_wine': 'wine_bar',
        'serves_beer': 'beer'
    }
    
    tags = []
    for place_type in types:
        if place_type in tag_map:
            tags.append(tag_map[place_type])
    
    return tags

def search_nearby_restaurants(
    latitude: float,
    longitude: float,
    radius_meters: int = 5000,
    cuisine: Optional[str] = None,
    max_results: int = 20
) -> List[Dict]:
    """
    Search for restaurants near a specific location
    """
    query = f"{cuisine} restaurants" if cuisine else "restaurants"
    
    return search_restaurants(
        query=query,
        location={'latitude': latitude, 'longitude': longitude},
        radius_meters=radius_meters,
        max_results=max_results
    )