from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import db
from models import Restaurant, Promo, RestaurantWithPromos, ChatMessage, ChatResponse
from typing import List, Optional
import os
from datetime import datetime, time as dt_time
from dotenv import load_dotenv
import math

load_dotenv()

app = FastAPI(title="Culinary Agent API", version="0.2.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="."), name="static")

@app.on_event("startup")
async def startup():
    """Connect to database on startup"""
    db.connect()
    print("✅ Connected to database")

@app.on_event("shutdown")
async def shutdown():
    """Close database connection on shutdown"""
    db.close()
    print("Database connection closed")

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two coordinates using Haversine formula
    Returns distance in kilometers
    """
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

@app.get("/")
async def root():
    """Serve the main interface"""
    return FileResponse("test_interface.html")

@app.get("/status")
async def status():
    return {"message": "Culinary Agent API v0.2", "status": "running"}

@app.get("/test")
async def test_interface():
    """Serve the test interface (legacy endpoint)"""
    return FileResponse("test_interface.html")

@app.get("/restaurants", response_model=List[dict])
async def get_restaurants(
    cuisine: Optional[str] = None,
    max_price: Optional[int] = None,
    tags: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    radius: Optional[float] = 5.0,  # Default 5km radius
    has_active_promos: Optional[bool] = None
):
    """
    Get restaurants with optional filters
    
    - cuisine: Filter by cuisine type
    - max_price: Maximum price range (1-4)
    - tags: Comma-separated tags
    - lat, lon: User location coordinates
    - radius: Search radius in kilometers (default 5km)
    - has_active_promos: Only show restaurants with active promos
    """
    cursor = db.get_cursor()
    
    query = "SELECT DISTINCT r.* FROM restaurants r"
    params = []
    conditions = ["1=1"]
    
    # Join with promos if filtering by active promos
    if has_active_promos:
        now = datetime.now()
        current_day = now.strftime('%A')
        current_time = now.time()
        current_date = now.date()
        
        query += """ 
            JOIN promos p ON r.id = p.restaurant_id
            WHERE %s = ANY(p.valid_days)
            AND p.start_time <= %s
            AND p.end_time >= %s
            AND p.valid_from <= %s
            AND p.valid_until >= %s
        """
        params.extend([current_day, current_time, current_time, current_date, current_date])
    else:
        query += " WHERE 1=1"
    
    if cuisine:
        conditions.append("LOWER(r.cuisine_type) = LOWER(%s)")
        params.append(cuisine)
    
    if max_price:
        conditions.append("r.price_range <= %s")
        params.append(max_price)
    
    if tags:
        tag_list = [t.strip() for t in tags.split(',')]
        conditions.append("r.tags && %s")
        params.append(tag_list)
    
    if len(conditions) > 1:
        query += " AND " + " AND ".join(conditions[1:])
    
    cursor.execute(query, params)
    restaurants = cursor.fetchall()
    
    # Filter by location if provided
    if lat is not None and lon is not None:
        restaurants_with_distance = []
        for resto in restaurants:
            distance = calculate_distance(lat, lon, float(resto['latitude']), float(resto['longitude']))
            if distance <= radius:
                resto_dict = dict(resto)
                resto_dict['distance_km'] = round(distance, 2)
                restaurants_with_distance.append(resto_dict)
        
        # Sort by distance
        restaurants_with_distance.sort(key=lambda x: x['distance_km'])
        restaurants = restaurants_with_distance
    
    cursor.close()
    return restaurants

@app.get("/restaurants/{restaurant_id}", response_model=RestaurantWithPromos)
async def get_restaurant(restaurant_id: str):
    """Get a specific restaurant with its promos"""
    cursor = db.get_cursor()
    
    # Get restaurant
    cursor.execute("SELECT * FROM restaurants WHERE id = %s", (restaurant_id,))
    restaurant = cursor.fetchone()
    
    if not restaurant:
        cursor.close()
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Get promos for this restaurant
    cursor.execute("SELECT * FROM promos WHERE restaurant_id = %s", (restaurant_id,))
    promos = cursor.fetchall()
    cursor.close()
    
    return {**restaurant, "promos": promos}

@app.get("/promos/active")
async def get_active_promos(
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    radius: Optional[float] = 5.0
):
    """
    Get all currently active promos
    Optionally filter by location
    """
    cursor = db.get_cursor()
    
    now = datetime.now()
    current_day = now.strftime('%A')
    current_time = now.time()
    current_date = now.date()
    
    query = """
        SELECT 
            r.*,
            p.id as promo_id,
            p.title as promo_title,
            p.description as promo_description,
            p.valid_days,
            p.start_time,
            p.end_time,
            p.valid_from,
            p.valid_until
        FROM restaurants r
        JOIN promos p ON r.id = p.restaurant_id
        WHERE 
            %s = ANY(p.valid_days)
            AND p.start_time <= %s
            AND p.end_time >= %s
            AND p.valid_from <= %s
            AND p.valid_until >= %s
    """
    
    cursor.execute(query, (current_day, current_time, current_time, current_date, current_date))
    results = cursor.fetchall()
    cursor.close()
    
    # Group promos by restaurant
    restaurants_dict = {}
    for row in results:
        resto_id = row['id']
        if resto_id not in restaurants_dict:
            restaurants_dict[resto_id] = {
                'id': row['id'],
                'name': row['name'],
                'address': row['address'],
                'latitude': float(row['latitude']),
                'longitude': float(row['longitude']),
                'cuisine_type': row['cuisine_type'],
                'price_range': row['price_range'],
                'phone': row['phone'],
                'tags': row['tags'],
                'promos': []
            }
        
        restaurants_dict[resto_id]['promos'].append({
            'id': row['promo_id'],
            'title': row['promo_title'],
            'description': row['promo_description'],
            'valid_days': row['valid_days'],
            'start_time': str(row['start_time']),
            'end_time': str(row['end_time'])
        })
    
    restaurants_list = list(restaurants_dict.values())
    
    # Filter by location if provided
    if lat is not None and lon is not None:
        restaurants_with_distance = []
        for resto in restaurants_list:
            distance = calculate_distance(lat, lon, resto['latitude'], resto['longitude'])
            if distance <= radius:
                resto['distance_km'] = round(distance, 2)
                restaurants_with_distance.append(resto)
        
        restaurants_with_distance.sort(key=lambda x: x['distance_km'])
        return restaurants_with_distance
    
    return restaurants_list

@app.get("/search")
async def search_restaurants(
    query: str,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    radius: Optional[float] = 5.0
):
    """
    Search restaurants by name, cuisine, or tags
    """
    cursor = db.get_cursor()
    
    search_query = """
        SELECT * FROM restaurants
        WHERE 
            LOWER(name) LIKE LOWER(%s)
            OR LOWER(cuisine_type) LIKE LOWER(%s)
            OR LOWER(description) LIKE LOWER(%s)
            OR EXISTS (
                SELECT 1 FROM unnest(tags) tag 
                WHERE LOWER(tag) LIKE LOWER(%s)
            )
    """
    
    search_pattern = f"%{query}%"
    cursor.execute(search_query, (search_pattern, search_pattern, search_pattern, search_pattern))
    restaurants = cursor.fetchall()
    cursor.close()
    
    # Filter by location if provided
    if lat is not None and lon is not None:
        restaurants_with_distance = []
        for resto in restaurants:
            distance = calculate_distance(lat, lon, float(resto['latitude']), float(resto['longitude']))
            if distance <= radius:
                resto_dict = dict(resto)
                resto_dict['distance_km'] = round(distance, 2)
                restaurants_with_distance.append(resto_dict)
        
        restaurants_with_distance.sort(key=lambda x: x['distance_km'])
        return restaurants_with_distance
    
    return restaurants

@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Chat endpoint powered by Claude AI with access to restaurant and promo database
    """
    try:
        # Simple approach - import and call
        from claude_agent import chat_with_claude_agent
        
        response_text = chat_with_claude_agent(
            user_message=message.message,
            user_location=message.user_location
        )
        
        return ChatResponse(response=response_text)
    
    except Exception as e:
        # Return a working fallback response
        return ChatResponse(
            response=f"*clears throat dramatically* 🎭\n\nAlright Albert, my friend! Even though my AI brain is having a tiny hiccup, I've still got your back on the food front! 🍽️\n\nWhat are you in the mood for today? Italian pasta? 🍝 Spicy Indonesian? 🌶️ Or maybe some comfort food to brighten your day? Just tell me what sounds good and I'll point you to the perfect spot! 😄"
        )

@app.get("/restaurant/{place_id}/reviews")
async def get_restaurant_reviews_endpoint(place_id: str):
    """
    Get detailed reviews for a specific restaurant
    """
    try:
        from google_places import get_restaurant_reviews
        reviews_data = get_restaurant_reviews(place_id)
        
        if reviews_data:
            return reviews_data
        else:
            raise HTTPException(status_code=404, detail="Restaurant not found or no reviews available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search-restaurant")
async def search_restaurant_endpoint(name: str, latitude: float = None, longitude: float = None):
    """
    Search for a restaurant by name and return its place_id
    """
    try:
        from google_places import search_restaurant_by_name
        
        location = None
        if latitude and longitude:
            location = {'latitude': latitude, 'longitude': longitude}
        
        place_id = search_restaurant_by_name(name, location)
        
        if place_id:
            return {"place_id": place_id, "restaurant_name": name}
        else:
            raise HTTPException(status_code=404, detail=f"Restaurant '{name}' not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/restaurant/{place_id}/photos")
async def get_restaurant_photos_endpoint(place_id: str, max_photos: int = 10):
    """
    Get photos for a specific restaurant
    """
    try:
        from google_places import get_restaurant_photos
        photos = get_restaurant_photos(place_id, max_photos=max_photos)
        
        if photos:
            return {"restaurant_photos": photos, "count": len(photos)}
        else:
            raise HTTPException(status_code=404, detail="No photos found for this restaurant")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/restaurant/filtered-reviews")
async def get_filtered_reviews_endpoint(request: dict):
    """
    Get filtered reviews based on specific criteria
    Expected request format:
    {
        "restaurant_name": "Pizza Hut",
        "rating_filter": 5,  // optional: specific rating
        "min_rating": 4,     // optional: minimum rating
        "max_rating": 5,     // optional: maximum rating
        "include_photos": true,  // optional: include photos
        "location": {"latitude": -6.2, "longitude": 106.8}  // optional
    }
    """
    try:
        from filter_agent import FilterAgent, FilterQuery
        from google_places import search_restaurant_by_name, get_restaurant_reviews
        
        restaurant_name = request.get("restaurant_name")
        if not restaurant_name:
            raise HTTPException(status_code=400, detail="restaurant_name is required")
        
        # Create filter query
        filter_query = FilterQuery(
            restaurant_name=restaurant_name,
            filter_type='reviews',
            rating_filter=request.get("rating_filter"),
            min_rating=request.get("min_rating"),
            max_rating=request.get("max_rating"),
            include_photos=request.get("include_photos", False),
            original_query=f"Filtered request for {restaurant_name}"
        )
        
        # Search for restaurant
        location = request.get("location")
        place_id = search_restaurant_by_name(restaurant_name, location)
        
        if not place_id:
            raise HTTPException(status_code=404, detail=f"Restaurant '{restaurant_name}' not found")
        
        # Get reviews with filtering
        restaurant_data = get_restaurant_reviews(place_id, include_photos=filter_query.include_photos)
        
        if restaurant_data:
            # Apply filters
            filter_agent = FilterAgent()
            original_reviews = restaurant_data['reviews'].copy()
            filtered_reviews = filter_agent.filter_reviews(original_reviews, filter_query)
            restaurant_data['reviews'] = filtered_reviews
            restaurant_data['filter_applied'] = {
                'original_count': len(original_reviews),
                'filtered_count': len(filtered_reviews),
                'filter_summary': filter_agent.generate_filter_summary(filter_query, len(original_reviews), len(filtered_reviews))
            }
            
            return restaurant_data
        else:
            raise HTTPException(status_code=404, detail="No review data available")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        cursor = db.get_cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database error: {str(e)}")