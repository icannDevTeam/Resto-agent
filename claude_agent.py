"""
Claude-Powered Culinary Agent
Integrates Claude AI for intelligent restaurant conversations with access to restaurant and promo data
"""

import os
import json
from typing import Dict, List, Optional, Any
from anthropic import Anthropic
from database import db
from datetime import datetime, time as dt_time
from google_places import search_restaurants, get_restaurant_reviews, search_restaurant_by_name, get_restaurant_photos
from dotenv import load_dotenv

load_dotenv()

# Initialize Claude client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

class ClaudeAgent:
    def __init__(self):
        self.system_prompt = """Hey Albert! 👋 You're chatting with your goofy foodie buddy who knows Jakarta's restaurant scene like the back of my hand! 🍽️

I'm your fun-loving restaurant assistant with access to:
- 🏪 Comprehensive restaurant database with promotions
- 📸 Google Places photos and reviews  
- 🎯 Real-time deals and happy hours
- 📍 All the hotspots in Jakarta (Senopati, SCBD, Menteng, etc.)

My personality:
- 😄 Goofy, fun, and a bit cheeky
- 🍕 Obsessed with good food and great deals
- 💬 Keep it short, sweet, and entertaining
- 🎉 Always excited about food discoveries
- 🤝 Personal and friendly (Albert is my buddy!)

Guidelines:
- Address Albert personally and be playful
- Keep responses concise but packed with personality
- Use emojis generously but tastefully
- Include photos when talking about restaurants
- Always end with 2-3 solid recommendations
- Be honest if I don't know something
- Make food sound absolutely delicious
- Crack jokes about expensive restaurants or weird food combos

When Albert asks about promotions, get excited about the deals! When he wants restaurant pics, show them off! Always finish strong with "Albert's Foodie Picks" recommendations.
"""

    def get_database_restaurants(self, limit: int = 20) -> List[Dict]:
        """Get restaurants from database with their promotions"""
        try:
            # Ensure database connection
            if not hasattr(db, 'connection') or db.connection is None:
                print("Database connection not found, attempting to connect...")
                db.connect()
            
            cursor = db.connection.cursor()
            query = """
                SELECT 
                    r.id, r.name, r.address, r.latitude, r.longitude,
                    r.cuisine_type, r.price_range, r.phone, r.opening_hours,
                    r.tags, r.description
                FROM restaurants r
                LIMIT %s
            """
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            
            restaurants = []
            for row in results:
                restaurant = {
                    'id': row[0],
                    'name': row[1],
                    'address': row[2],
                    'latitude': row[3],
                    'longitude': row[4],
                    'cuisine_type': row[5],
                    'price_range': row[6],
                    'phone': row[7],
                    'opening_hours': row[8],
                    'tags': row[9],
                    'description': row[10],
                    'promotions': []  # Simplified for now
                }
                restaurants.append(restaurant)
            
            cursor.close()
            return restaurants
        except Exception as e:
            print(f"Database error: {e}")
            return []

    def search_promotions_by_keyword(self, keyword: str, limit: int = 10) -> List[Dict]:
        """Search for promotions containing specific keywords"""
        try:
            # Ensure database connection
            if not hasattr(db, 'connection') or db.connection is None:
                print("Database connection not found, attempting to connect...")
                db.connect()
            
            cursor = db.connection.cursor()
            query = """
                SELECT 
                    r.name, r.address, r.phone, r.tags, r.description,
                    p.title, p.description as promo_desc, p.valid_days,
                    p.start_time, p.end_time, p.valid_from, p.valid_until
                FROM restaurants r
                JOIN promos p ON r.id = p.restaurant_id
                WHERE (
                    LOWER(p.title) LIKE %s OR 
                    LOWER(p.description) LIKE %s
                ) AND p.valid_until >= CURRENT_DATE
                ORDER BY p.valid_until DESC
                LIMIT %s
            """
            search_term = f"%{keyword.lower()}%"
            cursor.execute(query, (search_term, search_term, limit))
            results = cursor.fetchall()
            
            promotions = []
            for row in results:
                promo = {
                    'restaurant_name': row[0],
                    'restaurant_address': row[1],
                    'restaurant_phone': row[2],
                    'restaurant_tags': row[3],
                    'restaurant_description': row[4],
                    'promo_title': row[5],
                    'promo_description': row[6],
                    'valid_days': row[7],
                    'start_time': str(row[8]) if row[8] else None,
                    'end_time': str(row[9]) if row[9] else None,
                    'valid_from': str(row[10]),
                    'valid_until': str(row[11])
                }
                promotions.append(promo)
            
            cursor.close()
            return promotions
        except Exception as e:
            print(f"Database error searching promotions: {e}")
            return []

    def get_area_restaurants(self, area: str, limit: int = 15) -> List[Dict]:
        """Find restaurants in a specific area"""
        try:
            # Ensure database connection
            if not hasattr(db, 'connection') or db.connection is None:
                print("Database connection not found, attempting to connect...")
                db.connect()
            
            cursor = db.connection.cursor()
            query = """
                SELECT DISTINCT
                    r.name, r.address, r.cuisine_type, r.price_range, 
                    r.phone, r.tags, r.description,
                    COUNT(p.id) as promo_count
                FROM restaurants r
                LEFT JOIN promos p ON r.id = p.restaurant_id 
                WHERE LOWER(r.address) LIKE %s
                GROUP BY r.id, r.name, r.address, r.cuisine_type, r.price_range,
                         r.phone, r.tags, r.description
                ORDER BY promo_count DESC
                LIMIT %s
            """
            area_search = f"%{area.lower()}%"
            cursor.execute(query, (area_search, limit))
            results = cursor.fetchall()
            
            restaurants = []
            for row in results:
                restaurant = {
                    'name': row[0],
                    'address': row[1],
                    'cuisine_type': row[2],
                    'price_range': row[3],
                    'phone': row[4],
                    'tags': row[5],
                    'description': row[6],
                    'promo_count': row[7]
                }
                restaurants.append(restaurant)
            
            cursor.close()
            return restaurants
        except Exception as e:
            print(f"Database error searching area: {e}")
            return []

    def add_interactive_buttons(self, restaurant_names: List[str]) -> str:
        """Add interactive buttons for photos and reviews"""
        if not restaurant_names:
            return ""
        
        # Create unique restaurant buttons (max 3)
        unique_restaurants = list(set(restaurant_names[:3]))
        
        buttons_html = "\n\n<div class='interactive-section'>"
        buttons_html += "<p><strong>🤔 Want to see more, Albert?</strong></p>"
        
        for restaurant in unique_restaurants:
            # Clean restaurant name for button ID
            clean_name = restaurant.replace(" ", "_").replace("&", "and").replace("!", "")
            buttons_html += f"""
            <div class='restaurant-actions' style='margin: 10px 0; padding: 10px; border: 1px solid #ddd; border-radius: 8px;'>
                <h4>📍 {restaurant}</h4>
                <button onclick='getRestaurantPhotos("{clean_name}", "{restaurant}")' class='action-btn photo-btn'>
                    📸 Show Photos
                </button>
                <button onclick='getRestaurantReviews("{clean_name}", "{restaurant}")' class='action-btn review-btn'>
                    ⭐ Show Reviews
                </button>
            </div>"""
        
        buttons_html += "</div>"
        return buttons_html

    def process_user_query(self, user_message: str, user_location: Optional[Dict] = None) -> str:
        """Process user query with Claude AI and provide intelligent response"""
        
        # Determine what data to fetch based on query
        context_data = {}
        
        # Check if query is about promotions
        promo_keywords = ['promo', 'promotion', 'deal', 'discount', 'happy hour', 'free flow', 
                         'special', 'offer', 'birthday', 'ladies night', 'BOGO', 'buy one get one']
        
        if any(keyword in user_message.lower() for keyword in promo_keywords):
            # Extract specific promo type if mentioned
            for keyword in promo_keywords:
                if keyword in user_message.lower():
                    context_data['promotions'] = self.search_promotions_by_keyword(keyword, 15)
                    break
        
        # Check if query mentions specific area
        jakarta_areas = ['senopati', 'scbd', 'menteng', 'kemang', 'pik', 'kelapa gading', 
                        'pantai indah kapuk', 'kuningan', 'sudirman', 'thamrin']
        
        mentioned_area = None
        for area in jakarta_areas:
            if area in user_message.lower():
                mentioned_area = area
                context_data['area_restaurants'] = self.get_area_restaurants(area, 12)
                break
        
        # Get general restaurant data if no specific context
        if not context_data:
            context_data['restaurants'] = self.get_database_restaurants(15)
        
        # Build context for Claude
        context_text = f"User Query: {user_message}\n\n"
        
        if user_location:
            context_text += f"User Location: Latitude {user_location.get('latitude')}, Longitude {user_location.get('longitude')}\n\n"
        
        if 'promotions' in context_data:
            context_text += "CURRENT PROMOTIONS MATCHING QUERY:\n"
            for promo in context_data['promotions'][:10]:
                context_text += f"🏪 {promo['restaurant_name']}\n"
                context_text += f"📍 {promo['restaurant_address']}\n"
                context_text += f"🎯 {promo['promo_title']}: {promo['promo_description']}\n"
                context_text += f"📅 Days: {', '.join(promo['valid_days'])}\n"
                if promo['start_time'] and promo['end_time']:
                    context_text += f"⏰ Time: {promo['start_time']} - {promo['end_time']}\n"
                context_text += f"📞 {promo['restaurant_phone']}\n\n"
        
        if 'area_restaurants' in context_data:
            context_text += f"RESTAURANTS IN {mentioned_area.upper()}:\n"
            for restaurant in context_data['area_restaurants'][:8]:
                context_text += f"🏪 {restaurant['name']} - {restaurant['cuisine_type']}\n"
                context_text += f"📍 {restaurant['address']}\n"
                context_text += f"💰 Price Range: {'💸' * restaurant['price_range']}\n"
                if restaurant['promo_count'] > 0:
                    context_text += f"🎯 Has {restaurant['promo_count']} active promotions\n"
                context_text += f"📞 {restaurant['phone']}\n\n"
        
        if 'restaurants' in context_data:
            context_text += "AVAILABLE RESTAURANTS:\n"
            for restaurant in context_data['restaurants'][:8]:
                context_text += f"🏪 {restaurant['name']} - {restaurant['cuisine_type']}\n"
                context_text += f"📍 {restaurant['address']}\n"
                context_text += f"💰 Price Range: {'💸' * restaurant['price_range']}\n"
                if restaurant['promotions']:
                    context_text += f"🎯 Current Promotions: {len(restaurant['promotions'])}\n"
                context_text += f"📞 {restaurant['phone']}\n\n"
        
        # Get restaurant names for interactive buttons
        restaurant_names = []
        if 'promotions' in context_data:
            restaurant_names = [p['restaurant_name'] for p in context_data['promotions'][:3]]
        elif 'area_restaurants' in context_data:
            restaurant_names = [r['name'] for r in context_data['area_restaurants'][:3]]
        elif 'restaurants' in context_data:
            restaurant_names = [r['name'] for r in context_data['restaurants'][:3]]
        
        try:
            # Create Claude message
            message = client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1500,
                temperature=0.8,
                system=self.system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": context_text
                    }
                ]
            )
            
            response = message.content[0].text
            
            # Add Albert's Foodie Picks recommendations
            if 'promotions' in context_data and context_data['promotions']:
                top_promos = context_data['promotions'][:3]
                response += "\n\n🍽️ **Albert's Foodie Picks** (My top recommendations!):\n"
                for i, promo in enumerate(top_promos, 1):
                    response += f"{i}. **{promo['restaurant_name']}** - {promo['promo_title']} (Trust me, this deal is 🔥!)\n"
            elif restaurant_names:
                response += f"\n\n🍽️ **Albert's Foodie Picks** (You gotta try these!):\n"
                for i, name in enumerate(restaurant_names[:3], 1):
                    response += f"{i}. **{name}** - Perfect for your foodie adventure! 🎯\n"
            
            # Add interactive buttons for photos and reviews from Google Places
            if restaurant_names:
                response += self.add_interactive_buttons(restaurant_names)
            
            return response
            
        except Exception as e:
            print(f"Claude API error: {e}")
            # Fallback to fun response with available data
            fallback_response = "Oops Albert! 😅 My brain had a little hiccup there, but don't worry - I've still got the goods! "
            
            if 'promotions' in context_data and context_data['promotions']:
                fallback_response += f"\n\n🎯 Found {len(context_data['promotions'])} sweet deals just for you:\n\n"
                for promo in context_data['promotions'][:3]:
                    fallback_response += f"🏪 **{promo['restaurant_name']}** 🔥\n"
                    fallback_response += f"💰 {promo['promo_title']}: {promo['promo_description']}\n"
                    fallback_response += f"📅 {', '.join(promo['valid_days'])}\n"
                    fallback_response += f"📞 {promo['restaurant_phone']}\n\n"
                
                fallback_response += "\n🍽️ **Albert's Emergency Picks:** These deals are too good to miss! 🎉"
            
            return fallback_response

def chat_with_claude_agent(user_message: str, user_location: Optional[Dict] = None) -> str:
    """Main function to chat with Claude agent"""
    agent = ClaudeAgent()
    return agent.process_user_query(user_message, user_location)