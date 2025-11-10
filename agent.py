import anthropic
import os
import json
from datetime import datetime
from database import db
from typing import Optional, List, Dict, Any
from google_places import search_restaurants as google_search_restaurants, search_nearby_restaurants

client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

# Define tools that Claude can use - simplified to only Google Places API
TOOLS = [
    {
        "name": "search_google_places",
        "description": "Search for restaurants using Google Places API to get real-time, comprehensive restaurant data including ratings, reviews, opening hours, photos, and more. This searches live Google data for the most current restaurant information.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (e.g., 'Italian restaurants', 'sushi near me', 'best pizza', 'coffee shops', 'restaurants near me')"
                },
                "latitude": {
                    "type": "number",
                    "description": "User's latitude for location-based search"
                },
                "longitude": {
                    "type": "number",
                    "description": "User's longitude for location-based search"
                },
                "radius_meters": {
                    "type": "number",
                    "description": "Search radius in meters (default 5000m = 5km)",
                    "default": 5000
                },
                "max_results": {
                    "type": "number",
                    "description": "Maximum number of results to return (default 20)",
                    "default": 20
                }
            },
            "required": ["query"]
        }
    }
]

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in km"""
    import math
    R = 6371
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def execute_tool(tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a tool and return the results"""
    cursor = db.get_cursor()
    
    try:
        if tool_name == "search_restaurants":
            query = "SELECT DISTINCT r.* FROM restaurants r"
            params = []
            conditions = ["1=1"]
            
            # Handle active promos filter
            if tool_input.get('has_active_promos'):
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
            
            # Add filters
            if tool_input.get('cuisine'):
                conditions.append("LOWER(r.cuisine_type) = LOWER(%s)")
                params.append(tool_input['cuisine'])
            
            if tool_input.get('max_price'):
                conditions.append("r.price_range <= %s")
                params.append(tool_input['max_price'])
            
            if tool_input.get('tags'):
                conditions.append("r.tags && %s")
                params.append(tool_input['tags'])
            
            if len(conditions) > 1:
                query += " AND " + " AND ".join(conditions[1:])
            
            cursor.execute(query, params)
            restaurants = cursor.fetchall()
            
            # Location filtering
            if tool_input.get('latitude') and tool_input.get('longitude'):
                radius = tool_input.get('radius_km', 5.0)
                filtered = []
                for resto in restaurants:
                    distance = calculate_distance(
                        tool_input['latitude'], tool_input['longitude'],
                        float(resto['latitude']), float(resto['longitude'])
                    )
                    if distance <= radius:
                        resto_dict = dict(resto)
                        resto_dict['distance_km'] = round(distance, 2)
                        filtered.append(resto_dict)
                filtered.sort(key=lambda x: x['distance_km'])
                restaurants = filtered
            
            return {"restaurants": [dict(r) for r in restaurants]}
        
        elif tool_name == "get_active_promos":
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
                    p.end_time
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
            
            # Group by restaurant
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
                        'promos': []
                    }
                
                restaurants_dict[resto_id]['promos'].append({
                    'title': row['promo_title'],
                    'description': row['promo_description'],
                    'valid_days': row['valid_days'],
                    'start_time': str(row['start_time']),
                    'end_time': str(row['end_time'])
                })
            
            restaurants_list = list(restaurants_dict.values())
            
            # Location filtering
            if tool_input.get('latitude') and tool_input.get('longitude'):
                radius = tool_input.get('radius_km', 5.0)
                filtered = []
                for resto in restaurants_list:
                    distance = calculate_distance(
                        tool_input['latitude'], tool_input['longitude'],
                        resto['latitude'], resto['longitude']
                    )
                    if distance <= radius:
                        resto['distance_km'] = round(distance, 2)
                        filtered.append(resto)
                filtered.sort(key=lambda x: x['distance_km'])
                restaurants_list = filtered
            
            return {"restaurants_with_promos": restaurants_list}
        
        elif tool_name == "get_restaurant_details":
            cursor.execute("SELECT * FROM restaurants WHERE id = %s", (tool_input['restaurant_id'],))
            restaurant = cursor.fetchone()
            
            if not restaurant:
                return {"error": "Restaurant not found"}
            
            cursor.execute("SELECT * FROM promos WHERE restaurant_id = %s", (tool_input['restaurant_id'],))
            promos = cursor.fetchall()
            
            return {
                "restaurant": dict(restaurant),
                "promos": [dict(p) for p in promos]
            }
        
        elif tool_name == "search_by_keyword":
            query = """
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
            
            search_pattern = f"%{tool_input['query']}%"
            cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
            restaurants = cursor.fetchall()
            
            # Location filtering
            if tool_input.get('latitude') and tool_input.get('longitude'):
                radius = tool_input.get('radius_km', 5.0)
                filtered = []
                for resto in restaurants:
                    distance = calculate_distance(
                        tool_input['latitude'], tool_input['longitude'],
                        float(resto['latitude']), float(resto['longitude'])
                    )
                    if distance <= radius:
                        resto_dict = dict(resto)
                        resto_dict['distance_km'] = round(distance, 2)
                        filtered.append(resto_dict)
                filtered.sort(key=lambda x: x['distance_km'])
                restaurants = filtered
            
            return {"restaurants": [dict(r) for r in restaurants]}
        
        elif tool_name == "search_google_places":
            query = tool_input['query']
            location = None
            
            # Build location dict if coordinates provided
            if tool_input.get('latitude') and tool_input.get('longitude'):
                location = {
                    'latitude': tool_input['latitude'],
                    'longitude': tool_input['longitude']
                }
            
            # Search using Google Places API
            restaurants = google_search_restaurants(
                query=query,
                location=location,
                radius_meters=tool_input.get('radius_meters', 5000),
                max_results=tool_input.get('max_results', 20)
            )
            
            return {"google_restaurants": restaurants}
        
    finally:
        cursor.close()
    
    return {"error": "Unknown tool"}

def chat_with_agent(user_message: str, user_location: Optional[Dict[str, float]] = None) -> str:
    """
    Main function to chat with the Claude agent
    """
    # Build system prompt with context
    system_prompt = f"""You are a helpful culinary assistant for Jakarta, Indonesia. You help users:
- Find restaurants based on their preferences
- Discover current deals and promotions
- Get restaurant contact information and details
- Make dining recommendations

Current date and time: {datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}

When users ask about deals or promotions, always check what's currently active based on the day and time.
When users mention "near me" or ask about location, use the provided location coordinates.
Be conversational, friendly, and helpful. Format your responses in a clear, easy-to-read way.

User's location: {"Provided - you can use it for location-based searches" if user_location else "Not provided - ask if they want location-based recommendations"}
"""
    
    messages = [{"role": "user", "content": user_message}]
    
    # Initial API call
    response = client.messages.create(
        model="claude-3-5-sonnet-20240620",
        max_tokens=4096,
        tools=TOOLS,
        system=system_prompt,
        messages=messages
    )
    
    # Handle tool use in a loop
    while response.stop_reason == "tool_use":
        # Extract tool use
        tool_use_block = next(block for block in response.content if block.type == "tool_use")
        tool_name = tool_use_block.name
        tool_input = tool_use_block.input
        
        # Add location to tool input if available and not provided
        if user_location and 'latitude' not in tool_input:
            tool_input['latitude'] = user_location.get('latitude')
            tool_input['longitude'] = user_location.get('longitude')
        
        # Execute the tool
        tool_result = execute_tool(tool_name, tool_input)
        
        # Add assistant's response and tool result to messages
        messages.append({"role": "assistant", "content": response.content})
        messages.append({
            "role": "user",
            "content": [{
                "type": "tool_result",
                "tool_use_id": tool_use_block.id,
                "content": json.dumps(tool_result)
            }]
        })
        
        # Get next response
        response = client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=4096,
            tools=TOOLS,
            system=system_prompt,
            messages=messages
        )
    
    # Extract final text response
    final_response = ""
    for block in response.content:
        if hasattr(block, "text"):
            final_response += block.text
    
    return final_response