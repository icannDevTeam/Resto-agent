"""
Enhanced Culinary Agent - Uses Google Places API with intelligent filtering
Includes restaurant reviews, photos, and advanced filtering capabilities
"""

import os
from typing import Dict, List, Optional, Any
from google_places import search_restaurants, get_restaurant_reviews, search_restaurant_by_name, get_restaurant_photos
from filter_agent import FilterAgent, FilterQuery
import re
from dotenv import load_dotenv

load_dotenv()

# Initialize filter agent
filter_agent = FilterAgent()

def extract_area_from_query(query: str) -> str:
    """
    Extract area names from user query for better location-based searches
    """
    # Common area names in Jakarta and surrounding areas
    jakarta_areas = [
        'senopati', 'scbd', 'menteng', 'kemang', 'pondok indah', 'kelapa gading',
        'pluit', 'pik', 'pantai indah kapuk', 'sunter', 'kuningan', 'setiabudi',
        'sudirman', 'thamrin', 'blok m', 'fatmawati', 'cilandak', 'lebak bulus',
        'radio dalam', 'mayestik', 'cikini', 'sarinah', 'grand indonesia',
        'plaza indonesia', 'fx sudirman', 'pacific place', 'senayan city',
        'pondok indah mall', 'mall taman anggrek', 'central park', 'neo soho',
        'gading serpong', 'bsd', 'tangerang', 'bekasi', 'depok', 'bogor',
        'jakarta selatan', 'jakarta pusat', 'jakarta utara', 'jakarta barat',
        'jakarta timur', 'south jakarta', 'central jakarta', 'north jakarta',
        'west jakarta', 'east jakarta'
    ]
    
    query_lower = query.lower()
    found_areas = []
    
    for area in jakarta_areas:
        if area in query_lower:
            found_areas.append(area)
    
    # Return the longest matching area (more specific)
    if found_areas:
        return max(found_areas, key=len)
    
    return ""

def format_restaurant_search_response(restaurants: List[Dict], search_query: str) -> str:
    """
    Format restaurant search results into a clean, focused listing
    """
    if not restaurants:
        return f"Sorry, I couldn't find any restaurants for '{search_query}'. Try a different search term or location."
    
    # Create professional restaurant listing
    response = f'''
<div class="restaurant-search-results" style="margin: 20px 0;">
    <div class="search-header" style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        text-align: center;
    ">
        <h2 style="margin: 0 0 8px 0; font-size: 24px;">🍽️ Restaurant Search Results</h2>
        <p style="margin: 0; opacity: 0.9; font-size: 16px;">Found {len(restaurants)} restaurants for "{search_query}"</p>
    </div>
'''
    
    # Create restaurant cards
    for i, restaurant in enumerate(restaurants[:8], 1):  # Show top 8 restaurants
        # Generate star display
        rating = restaurant.get('rating', 0)
        if rating > 0:
            stars_filled = "★" * int(rating)
            stars_empty = "☆" * (5 - int(rating))
            star_display = f'<span style="color: #ffa500; font-size: 16px;">{stars_filled}{stars_empty}</span>'
            rating_text = f'{rating}/5'
        else:
            star_display = '<span style="color: #ccc;">No rating</span>'
            rating_text = 'No rating'
        
        # Format distance
        distance_text = ""
        if restaurant.get('distance'):
            distance_text = f'<span style="color: #666; font-size: 13px;">📍 {restaurant["distance"]:.1f} km away</span>'
        
        # Format price level
        price_display = ""
        if restaurant.get('price_level') and restaurant['price_level'] != 'Not specified':
            price_display = f'<span style="background: #e3f2fd; color: #1976d2; padding: 3px 8px; border-radius: 12px; font-size: 12px; font-weight: 500;">💰 {restaurant["price_level"]}</span>'
        
        # Create restaurant card
        response += f'''
    <div class="restaurant-card" style="
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 15px rgba(0,0,0,0.15)'" 
       onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.1)'">
        
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
            <div style="flex: 1;">
                <h3 style="margin: 0 0 8px 0; color: #333; font-size: 20px; font-weight: 600;">
                    {i}. {restaurant['name']}
                </h3>
                <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 10px;">
                    <div style="display: flex; align-items: center; gap: 5px;">
                        {star_display}
                        <span style="color: #666; font-size: 14px;">
                            {rating_text} ({restaurant.get('total_ratings', 'No reviews')})
                        </span>
                    </div>
                    {price_display}
                </div>
            </div>
        </div>
        
        <div style="margin-bottom: 12px;">'''
        
        # Add cuisine types
        if restaurant.get('cuisine_types'):
            cuisine_tags = []
            for cuisine in restaurant['cuisine_types'][:3]:  # Show max 3 cuisine types
                cuisine_tags.append(f'<span style="background: #f0f8ff; color: #1976d2; padding: 2px 8px; border-radius: 8px; font-size: 12px; margin-right: 5px;">{cuisine}</span>')
            response += f'<div style="margin-bottom: 8px;">🍽️ {" ".join(cuisine_tags)}</div>'
        
        # Add address
        if restaurant.get('address'):
            response += f'<div style="color: #666; font-size: 14px; margin-bottom: 5px;">📍 {restaurant["address"]}</div>'
        
        # Add distance
        if distance_text:
            response += f'<div style="margin-bottom: 5px;">{distance_text}</div>'
        
        # Add phone if available
        if restaurant.get('phone'):
            response += f'<div style="color: #666; font-size: 14px;">📞 {restaurant["phone"]}</div>'
        
        response += '''
        </div>
        
        <div style="display: flex; gap: 10px; margin-top: 15px; padding-top: 15px; border-top: 1px solid #f0f0f0;">
            <button onclick="requestReviews('{name}')" style="
                background: #007bff; color: white; border: none; padding: 6px 12px; 
                border-radius: 6px; font-size: 12px; cursor: pointer;
                transition: background 0.2s ease;
            " onmouseover="this.style.background='#0056b3'" onmouseout="this.style.background='#007bff'">
                📝 View Reviews
            </button>
            <button onclick="requestPhotos('{name}')" style="
                background: #28a745; color: white; border: none; padding: 6px 12px; 
                border-radius: 6px; font-size: 12px; cursor: pointer;
                transition: background 0.2s ease;
            " onmouseover="this.style.background='#1e7e34'" onmouseout="this.style.background='#28a745'">
                📸 View Photos
            </button>
        </div>
    </div>'''.format(name=restaurant['name'])
    
    # Add remaining count if more than 8
    if len(restaurants) > 8:
        response += f'''
    <div style="text-align: center; margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 8px; color: #666;">
        📋 <strong>+{len(restaurants) - 8} more restaurants found</strong> - Try refining your search for more specific results
    </div>'''
    
    # Add helpful actions section
    response += '''
    <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 20px; border-radius: 12px; margin: 20px 0; text-align: center;">
        <div style="font-size: 24px; margin-bottom: 10px;">💡</div>
        <h3 style="margin: 0 0 10px 0;">Want More Details?</h3>
        <p style="margin: 0; opacity: 0.9; font-size: 14px;">
            Click the buttons above or ask me: "Show me reviews for [restaurant name]" or "Show me photos of [restaurant name]"
        </p>
    </div>
</div>

<script>
function requestReviews(restaurantName) {
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.value = `Show me reviews for ${restaurantName}`;
        if (window.sendMessage) window.sendMessage();
    }
}

function requestPhotos(restaurantName) {
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.value = `Show me photos of ${restaurantName}`;
        if (window.sendMessage) window.sendMessage();
    }
}
</script>
'''
    
    return response

def format_reviews_response(restaurant_data: dict, filter_query: Optional[FilterQuery] = None) -> str:
    """
    Format restaurant reviews into a nicely structured response with filtering
    """
    if not restaurant_data:
        return "Sorry, I couldn't find review information for that restaurant."
    
    try:
        # Create restaurant header with nice styling
        stars_filled = "★" * int(restaurant_data['rating'])
        stars_empty = "☆" * (5 - int(restaurant_data['rating']))
        star_display = stars_filled + stars_empty
        
        response = f'''
<div class="restaurant-header" style="
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 25px;
    border-radius: 15px;
    margin: 20px 0;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
">
    <h1 style="margin: 0 0 15px 0; font-size: 28px; font-weight: 700;">
        🍽️ {restaurant_data['name']}
    </h1>
    <div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: center;">
        <div class="rating-info" style="display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 20px; letter-spacing: 2px;">{star_display}</span>
            <span style="font-size: 18px; font-weight: 600;">
                {restaurant_data['rating']}/5.0
            </span>
            <span style="opacity: 0.9;">
                ({restaurant_data['total_ratings']} reviews)
            </span>
        </div>
    </div>
    <div style="margin-top: 15px; display: flex; flex-wrap: wrap; gap: 15px; font-size: 14px;">
        <div style="display: flex; align-items: center; gap: 5px;">
            📍 {restaurant_data['address']}
        </div>'''
        
        if restaurant_data.get('price_level') and restaurant_data['price_level'] != 'Not specified':
            response += f'''
        <div style="display: flex; align-items: center; gap: 5px;">
            💰 {restaurant_data['price_level']}
        </div>'''
        
        status_icon = "✅" if restaurant_data.get('business_status', '').lower() == 'operational' else "❓"
        response += f'''
        <div style="display: flex; align-items: center; gap: 5px;">
            {status_icon} {restaurant_data.get('business_status', 'Unknown')}
        </div>
    </div>
</div>

'''
        
        # Handle filtered reviews
        reviews = restaurant_data.get('reviews', [])
        original_count = len(reviews)
        
        if filter_query:
            reviews = filter_agent.filter_reviews(reviews, filter_query)
            filtered_count = len(reviews)
            
            if filtered_count != original_count:
                filter_summary = filter_agent.generate_filter_summary(filter_query, original_count, filtered_count)
                response += f'''
<div class="filter-info" style="
    background: #e3f2fd;
    border: 1px solid #2196f3;
    border-radius: 10px;
    padding: 15px;
    margin: 20px 0;
    display: flex;
    align-items: center;
    gap: 10px;
">
    <span style="font-size: 20px;">🔍</span>
    <div>
        <strong>Filter Applied:</strong> {filter_summary}
    </div>
</div>
'''
        
        if reviews:
            response += "## Customer Reviews:\n\n"
            
            # Create structured reviews container
            response += '<div class="reviews-container" style="margin: 20px 0;">\n'
            
            for i, review in enumerate(reviews[:8], 1):  # Show up to 8 filtered reviews
                # Generate star display
                stars_filled = "★" * review['rating']
                stars_empty = "☆" * (5 - review['rating'])
                star_display = stars_filled + stars_empty
                
                # Clean the review text to avoid encoding issues
                review_text = review['text'].encode('ascii', 'ignore').decode('ascii')
                
                # Create review card
                response += f'''
<div class="review-card" style="
    background: #fff; 
    border: 1px solid #e0e0e0; 
    border-radius: 12px; 
    padding: 20px; 
    margin: 15px 0; 
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    transition: box-shadow 0.3s ease;
">
    <div class="review-header" style="
        display: flex; 
        justify-content: space-between; 
        align-items: center; 
        margin-bottom: 12px; 
        padding-bottom: 10px; 
        border-bottom: 1px solid #f0f0f0;
    ">
        <div class="reviewer-info" style="display: flex; align-items: center; gap: 10px;">
            <div class="avatar" style="
                width: 40px; 
                height: 40px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 50%; 
                display: flex; 
                align-items: center; 
                justify-content: center; 
                color: white; 
                font-weight: bold; 
                font-size: 16px;
            ">
                {review['author_name'][0].upper()}
            </div>
            <div>
                <div class="author-name" style="font-weight: 600; color: #333; font-size: 16px;">
                    {review['author_name']}
                </div>
                <div class="review-date" style="color: #666; font-size: 13px;">
                    {review['relative_time']}
                </div>
            </div>
        </div>
        <div class="rating-display" style="
            display: flex; 
            align-items: center; 
            gap: 8px; 
            background: #f8f9fa; 
            padding: 6px 12px; 
            border-radius: 20px;
        ">
            <span class="stars" style="color: #ffa500; font-size: 18px; letter-spacing: 2px;">
                {star_display}
            </span>
            <span class="rating-number" style="font-weight: 600; color: #333; font-size: 14px;">
                {review['rating']}/5
            </span>
        </div>
    </div>
    <div class="review-content" style="
        color: #444; 
        line-height: 1.6; 
        font-size: 15px; 
        margin-top: 12px;
        padding: 12px 0;
    ">
        <div style="
            position: relative; 
            padding-left: 20px; 
            border-left: 3px solid #e3f2fd;
        ">
            <span style="
                position: absolute; 
                left: -8px; 
                top: -2px; 
                color: #2196f3; 
                font-size: 18px;
            ">"</span>
            {review_text}
            <span style="color: #2196f3; font-size: 18px;">"</span>
        </div>
    </div>
</div>'''
            
            response += '\n</div>\n\n'
            
            if len(reviews) > 8:
                response += f'<div style="text-align: center; margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 8px; color: #666;">\n'
                response += f'📝 <strong>{len(reviews) - 8} more reviews available</strong> - Try refining your search for more specific results\n'
                response += f'</div>\n\n'
        else:
            if filter_query and original_count > 0:
                response += '''
<div class="no-reviews" style="
    text-align: center;
    padding: 40px 20px;
    background: #fff3cd;
    border: 1px solid #ffeaa7;
    border-radius: 12px;
    margin: 20px 0;
">
    <div style="font-size: 48px; margin-bottom: 15px;">🔍</div>
    <h3 style="color: #856404; margin: 0 0 10px 0;">No Matching Reviews</h3>
    <p style="color: #856404; margin: 0;">
        No reviews match your filter criteria. Try adjusting your search terms.
    </p>
</div>
'''
            else:
                response += '''
<div class="no-reviews" style="
    text-align: center;
    padding: 40px 20px;
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 12px;
    margin: 20px 0;
">
    <div style="font-size: 48px; margin-bottom: 15px;">📝</div>
    <h3 style="color: #6c757d; margin: 0 0 10px 0;">No Reviews Available</h3>
    <p style="color: #6c757d; margin: 0;">
        No detailed reviews are available for this restaurant yet.
    </p>
</div>
'''
        
        # Add photos if requested
        photos = restaurant_data.get('photos', [])
        if photos and filter_query and filter_query.include_photos:
            response += f'''
<div class="photos-section" style="margin: 30px 0;">
    <h2 style="
        color: #333;
        border-bottom: 3px solid #667eea;
        padding-bottom: 10px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 10px;
    ">
        📸 Restaurant Photos <span style="color: #666; font-size: 16px; font-weight: normal;">({len(photos)} available)</span>
    </h2>
</div>'''
            
            # Create compact photo grid for reviews
            response += '<div class="photo-grid-compact" style="display: flex; gap: 10px; flex-wrap: wrap; margin: 15px 0;">\n'
            
            for i, photo in enumerate(photos[:6], 1):  # Show first 6 photos
                response += f'''
<div class="photo-compact" style="flex: 0 0 120px;">
    <img src="{photo['thumbnail_url']}" 
         alt="Photo {i}" 
         style="width: 120px; height: 90px; object-fit: cover; border-radius: 6px; cursor: pointer; border: 2px solid #ddd;"
         onclick="openFullImage('{photo['photo_url']}', 'Photo {i} of {restaurant_data['name']}')"
         onerror="this.style.display='none';">
</div>'''
            
            response += '\n</div>\n\n'
            
            if len(photos) > 6:
                response += f"*...and {len(photos) - 6} more photos available.*\n\n"
        
        # Add helpful tips and modal JavaScript
        response += '''
<div class="tips-section" style="
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 30px 0;
    text-align: center;
">
    <div style="font-size: 24px; margin-bottom: 10px;">💡</div>
    <h3 style="margin: 0 0 10px 0;">Pro Tips</h3>
    <p style="margin: 0; opacity: 0.9;">
        Try specific filters like "5 star reviews only", "show photos", or "reviews with photos" for more targeted results!
    </p>
</div>

<script>
function openFullImage(url, title) {
    // Create modal overlay
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
        background: rgba(0,0,0,0.9); z-index: 10000; display: flex; 
        align-items: center; justify-content: center; cursor: pointer;
        animation: fadeIn 0.3s ease;
    `;
    
    // Create image container
    const imageContainer = document.createElement('div');
    imageContainer.style.cssText = `
        position: relative; max-width: 90%; max-height: 90%;
        animation: zoomIn 0.3s ease;
    `;
    
    // Create image
    const img = document.createElement('img');
    img.src = url;
    img.alt = title;
    img.style.cssText = `
        max-width: 100%; max-height: 100%; object-fit: contain;
        border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    `;
    
    // Create close button
    const closeBtn = document.createElement('button');
    closeBtn.innerHTML = '×';
    closeBtn.style.cssText = `
        position: absolute; top: -15px; right: -15px;
        background: #fff; border: none; border-radius: 50%;
        width: 40px; height: 40px; font-size: 24px;
        cursor: pointer; box-shadow: 0 2px 10px rgba(0,0,0,0.3);
        display: flex; align-items: center; justify-content: center;
    `;
    
    // Add close functionality
    const closeModal = () => {
        modal.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => document.body.removeChild(modal), 300);
    };
    
    modal.onclick = closeModal;
    closeBtn.onclick = closeModal;
    
    imageContainer.appendChild(img);
    imageContainer.appendChild(closeBtn);
    modal.appendChild(imageContainer);
    document.body.appendChild(modal);
}

// Add CSS animations
if (!document.getElementById('modal-animations')) {
    const style = document.createElement('style');
    style.id = 'modal-animations';
    style.textContent = `
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes fadeOut { from { opacity: 1; } to { opacity: 0; } }
        @keyframes zoomIn { from { transform: scale(0.8); } to { transform: scale(1); } }
        .review-card:hover { box-shadow: 0 4px 15px rgba(0,0,0,0.15) !important; }
    `;
    document.head.appendChild(style);
}
</script>
'''
        
        return response
        
    except Exception as e:
        return f"Error formatting reviews: {str(e)}"

def format_photos_response(restaurant_name: str, photos: List[Dict]) -> str:
    """
    Format restaurant photos into a structured response with embedded images
    """
    if not photos:
        return f"Sorry, no photos are available for {restaurant_name}."
    
    try:
        response = f"# Photos of {restaurant_name}\n\n"
        response += f"Found {len(photos)} restaurant photos - Click on images to view full size:\n\n"
        
        # Create HTML for image gallery
        response += '<div class="photo-gallery" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin: 20px 0;">\n'
        
        for i, photo in enumerate(photos, 1):
            response += f'''
<div class="photo-item" style="border: 1px solid #ddd; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <div style="position: relative;">
        <img src="{photo['thumbnail_url']}" 
             alt="Photo {i} of {restaurant_name}" 
             style="width: 100%; height: 200px; object-fit: cover; cursor: pointer;"
             onclick="openFullImage('{photo['photo_url']}', 'Photo {i} of {restaurant_name}')"
             onerror="this.style.display='none'; this.nextElementSibling.style.display='block';">
        <div style="display: none; width: 100%; height: 200px; background: #f5f5f5; display: flex; align-items: center; justify-content: center; color: #666;">
            📷 Image unavailable
        </div>
        <div style="position: absolute; bottom: 5px; right: 5px; background: rgba(0,0,0,0.7); color: white; padding: 2px 6px; border-radius: 3px; font-size: 12px;">
            #{i}
        </div>
    </div>
    <div style="padding: 10px;">
        <div style="font-size: 14px; color: #666;">Photo #{i}</div>
        <div style="font-size: 12px; color: #999;">{photo['width']}×{photo['height']}px</div>
        <a href="{photo['photo_url']}" target="_blank" style="font-size: 12px; color: #007bff; text-decoration: none;">View Full Size →</a>
    </div>
</div>'''
        
        response += '\n</div>\n\n'
        
        # Add JavaScript for image modal
        response += '''
<script>
function openFullImage(url, title) {
    // Create modal overlay
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
        background: rgba(0,0,0,0.9); z-index: 10000; display: flex; 
        align-items: center; justify-content: center; cursor: pointer;
    `;
    
    // Create image
    const img = document.createElement('img');
    img.src = url;
    img.alt = title;
    img.style.cssText = `
        max-width: 90%; max-height: 90%; object-fit: contain;
        border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    `;
    
    // Add close functionality
    modal.onclick = () => document.body.removeChild(modal);
    
    modal.appendChild(img);
    document.body.appendChild(modal);
}
</script>
'''
        
        response += "**Tip:** Click on any image to view full size, or ask for 'reviews with photos' to see both reviews and images!"
        return response
        
    except Exception as e:
        return f"Error formatting photos: {str(e)}"

def search_restaurants_simple(query: str, latitude: Optional[float] = None, longitude: Optional[float] = None, radius_meters: int = 5000, max_results: int = 20) -> Dict[str, Any]:
    """
    Simple restaurant search using Google Places API
    """
    location = None
    if latitude and longitude:
        location = {
            'latitude': latitude,
            'longitude': longitude
        }
    
    try:
        restaurants = search_restaurants(
            query=query,
            location=location,
            radius_meters=radius_meters,
            max_results=max_results
        )
        return {
            "success": True,
            "restaurants": restaurants,
            "count": len(restaurants)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "restaurants": []
        }

def chat_with_simple_agent(user_message: str, user_location: Optional[Dict[str, float]] = None) -> str:
    """
    Simple agent that processes user queries and returns Google Places results
    Now handles both restaurant search and reviews requests
    """
    
    # Extract location if provided
    latitude = user_location.get('latitude') if user_location else None
    longitude = user_location.get('longitude') if user_location else None
    location = {'latitude': latitude, 'longitude': longitude} if latitude and longitude else None
    
    # Parse the query using the filter agent
    filter_query = filter_agent.parse_query(user_message)
    
    # Improved decision logic - be more specific about what user wants
    message_lower = user_message.lower()
    
    # Check for explicit review/photo requests
    is_review_request = any(keyword in message_lower for keyword in [
        'review', 'rating', 'star', 'feedback', 'opinion', 'experience'
    ])
    
    is_photo_request = any(keyword in message_lower for keyword in [
        'photo', 'image', 'picture', 'pic', 'gallery'
    ])
    
    # Check for search-only keywords
    is_search_request = any(keyword in message_lower for keyword in [
        'find', 'search', 'near me', 'nearby', 'around', 'list', 'show restaurants', 'restaurants in'
    ])
    
    # Decide what to do based on the request type
    if (is_review_request or is_photo_request) and filter_query.restaurant_name:
        # Handle specific review/photo requests
        restaurant_name = filter_query.restaurant_name
        
        # Search for the restaurant first
        place_id = search_restaurant_by_name(restaurant_name, location)
        
        if place_id:
            # Handle different request types
            if is_photo_request or filter_query.filter_type == 'photos':
                # Get photos only
                photos = get_restaurant_photos(place_id, max_photos=10)
                if photos:
                    return format_photos_response(restaurant_name, photos)
                else:
                    return f"Sorry, no photos are available for {restaurant_name}."
            
            else:
                # Get reviews with optional photos
                include_photos = filter_agent.should_include_photos(filter_query)
                restaurant_data = get_restaurant_reviews(place_id, include_photos=include_photos)
                
                if restaurant_data:
                    return format_reviews_response(restaurant_data, filter_query)
                else:
                    return f"Sorry, no review data is available for {restaurant_name}."
        else:
            return f"I couldn't find a restaurant named '{restaurant_name}'. Please check the spelling or try searching for restaurants first."
    
    elif (is_review_request or is_photo_request) and not filter_query.restaurant_name:
        return "Please specify which restaurant you'd like information for. Examples:\n• 'Show me 5 star reviews for Pizza Hut'\n• 'McDonald's photos'\n• 'Starbucks reviews above 4 stars'\n• 'KFC reviews with photos'"
    
    # Regular restaurant search
    else:
        # Enhanced query processing for better area-based searches
        query = user_message.lower()
        
        # Extract area names from the query for better location-based search
        area_keywords = extract_area_from_query(query)
        
        # If area is mentioned in query, expand the search radius and include area in query
        if area_keywords:
            query = f"{query} {area_keywords}"
            search_radius = 10000  # 10km for area-based searches
        else:
            search_radius = 5000   # 5km for general searches
        
        # Default to searching for restaurants if no specific type mentioned
        if not any(keyword in query for keyword in ['coffee', 'pizza', 'sushi', 'italian', 'chinese', 'food', 'restaurant', 'cafe']):
            query = f"restaurants {query}"
        
        # Search using Google Places
        result = search_restaurants_simple(
            query=query,
            latitude=latitude,
            longitude=longitude,
            radius_meters=search_radius,
            max_results=15  # Increased for area-based searches
        )
        
        if not result["success"]:
            return f"Sorry, I encountered an error: {result['error']}"
        
        restaurants = result["restaurants"]
        
        if not restaurants:
            return f"Sorry, I couldn't find any restaurants matching '{user_message}'. Try a different search term or location."
        
        # Format clean restaurant listing response
        response = format_restaurant_search_response(restaurants, user_message)
        return response