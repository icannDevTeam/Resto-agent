"""
Filter Agent - Middleware for intelligent query filtering and processing
Handles specific filtering requests for reviews, ratings, and photos
"""

import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

@dataclass
class FilterQuery:
    """Structured query with filtering parameters"""
    restaurant_name: str
    filter_type: str  # 'reviews', 'ratings', 'photos', 'mixed'
    rating_filter: Optional[int] = None  # Filter by specific rating (1-5)
    min_rating: Optional[int] = None
    max_rating: Optional[int] = None
    include_photos: bool = False
    review_keywords: List[str] = None
    original_query: str = ""

class FilterAgent:
    """
    Intelligent filtering agent that processes user queries
    and extracts filtering parameters
    """
    
    def __init__(self):
        self.review_keywords = [
            'reviews', 'review', 'feedback', 'comments', 'opinions',
            'what people say', 'what do people think', 'customer feedback'
        ]
        
        self.rating_keywords = [
            'rating', 'ratings', 'stars', 'score', 'rated'
        ]
        
        self.photo_keywords = [
            'photos', 'pictures', 'images', 'pics', 'show me photos',
            'restaurant photos', 'food photos', 'interior photos'
        ]
    
    def parse_query(self, user_query: str) -> FilterQuery:
        """
        Parse user query and extract filtering parameters
        """
        query_lower = user_query.lower()
        
        # Extract restaurant name
        restaurant_name = self._extract_restaurant_name(user_query)
        
        # Determine filter type
        filter_type = self._determine_filter_type(query_lower)
        
        # Extract rating filters
        rating_filter, min_rating, max_rating = self._extract_rating_filters(query_lower)
        
        # Check for photo requests
        include_photos = any(keyword in query_lower for keyword in self.photo_keywords)
        
        # Extract review keywords for filtering
        review_keywords = self._extract_review_keywords(query_lower)
        
        return FilterQuery(
            restaurant_name=restaurant_name,
            filter_type=filter_type,
            rating_filter=rating_filter,
            min_rating=min_rating,
            max_rating=max_rating,
            include_photos=include_photos,
            review_keywords=review_keywords,
            original_query=user_query
        )
    
    def _extract_restaurant_name(self, query: str) -> str:
        """Extract restaurant name from query"""
        # Remove common filter words
        filter_words = [
            'show', 'me', 'get', 'find', 'reviews', 'review', 'ratings', 'rating',
            'photos', 'pictures', 'images', 'for', 'of', 'about', 'the', 'a',
            'with', 'star', 'stars', 'only', 'filter', 'good', 'bad', 'best',
            'worst', 'top', 'bottom', 'high', 'low', 'above', 'below', 'under',
            'over', 'minimum', 'maximum', 'min', 'max'
        ]
        
        # Remove rating numbers and related words
        query_clean = re.sub(r'\b[1-5]\s*star[s]?\b', '', query, flags=re.IGNORECASE)
        query_clean = re.sub(r'\b[1-5]\s*rating[s]?\b', '', query_clean, flags=re.IGNORECASE)
        query_clean = re.sub(r'\b[1-5]/5\b', '', query_clean)
        
        words = query_clean.lower().split()
        restaurant_words = [word for word in words if word not in filter_words]
        
        return ' '.join(restaurant_words).strip()
    
    def _determine_filter_type(self, query_lower: str) -> str:
        """Determine the main filter type requested"""
        has_reviews = any(keyword in query_lower for keyword in self.review_keywords)
        has_ratings = any(keyword in query_lower for keyword in self.rating_keywords)
        has_photos = any(keyword in query_lower for keyword in self.photo_keywords)
        
        if has_photos and (has_reviews or has_ratings):
            return 'mixed'
        elif has_photos:
            return 'photos'
        elif has_ratings and not has_reviews:
            return 'ratings'
        elif has_reviews:
            return 'reviews'
        else:
            return 'mixed'
    
    def _extract_rating_filters(self, query_lower: str) -> tuple:
        """Extract rating filter parameters"""
        rating_filter = None
        min_rating = None
        max_rating = None
        
        # Look for specific rating (e.g., "5 star reviews", "4 rating only")
        specific_rating_match = re.search(r'\b([1-5])\s*(?:star[s]?|rating[s]?)\s*(?:only|reviews?|comments?)', query_lower)
        if specific_rating_match:
            rating_filter = int(specific_rating_match.group(1))
        
        # Look for minimum rating (e.g., "above 4 stars", "minimum 3 rating")
        min_rating_match = re.search(r'(?:above|over|minimum|min|at least)\s*([1-5])\s*(?:star[s]?|rating[s]?)', query_lower)
        if min_rating_match:
            min_rating = int(min_rating_match.group(1))
        
        # Look for maximum rating (e.g., "below 3 stars", "maximum 2 rating")
        max_rating_match = re.search(r'(?:below|under|maximum|max|at most)\s*([1-5])\s*(?:star[s]?|rating[s]?)', query_lower)
        if max_rating_match:
            max_rating = int(max_rating_match.group(1))
        
        # Look for range (e.g., "3 to 4 star reviews")
        range_match = re.search(r'([1-5])\s*(?:to|-)\s*([1-5])\s*(?:star[s]?|rating[s]?)', query_lower)
        if range_match:
            min_rating = int(range_match.group(1))
            max_rating = int(range_match.group(2))
        
        return rating_filter, min_rating, max_rating
    
    def _extract_review_keywords(self, query_lower: str) -> List[str]:
        """Extract keywords for review content filtering"""
        keywords = []
        
        # Look for specific topics mentioned
        topic_patterns = [
            r'about\s+(\w+)',
            r'regarding\s+(\w+)',
            r'mentioning\s+(\w+)',
            r'containing\s+(\w+)'
        ]
        
        for pattern in topic_patterns:
            matches = re.findall(pattern, query_lower)
            keywords.extend(matches)
        
        return keywords
    
    def filter_reviews(self, reviews: List[Dict], filter_query: FilterQuery) -> List[Dict]:
        """
        Filter reviews based on the parsed query parameters
        """
        if not reviews:
            return reviews
        
        filtered_reviews = reviews.copy()
        
        # Filter by specific rating
        if filter_query.rating_filter:
            filtered_reviews = [r for r in filtered_reviews if r.get('rating') == filter_query.rating_filter]
        
        # Filter by minimum rating
        if filter_query.min_rating:
            filtered_reviews = [r for r in filtered_reviews if r.get('rating', 0) >= filter_query.min_rating]
        
        # Filter by maximum rating
        if filter_query.max_rating:
            filtered_reviews = [r for r in filtered_reviews if r.get('rating', 0) <= filter_query.max_rating]
        
        # Filter by review content keywords
        if filter_query.review_keywords:
            for keyword in filter_query.review_keywords:
                filtered_reviews = [
                    r for r in filtered_reviews 
                    if keyword.lower() in r.get('text', '').lower()
                ]
        
        return filtered_reviews
    
    def should_include_photos(self, filter_query: FilterQuery) -> bool:
        """Determine if photos should be included in response"""
        return filter_query.include_photos or filter_query.filter_type in ['photos', 'mixed']
    
    def generate_filter_summary(self, filter_query: FilterQuery, total_reviews: int, filtered_count: int) -> str:
        """Generate a summary of applied filters"""
        summary_parts = []
        
        if filter_query.rating_filter:
            summary_parts.append(f"{filter_query.rating_filter}-star reviews only")
        elif filter_query.min_rating and filter_query.max_rating:
            summary_parts.append(f"{filter_query.min_rating}-{filter_query.max_rating} star reviews")
        elif filter_query.min_rating:
            summary_parts.append(f"{filter_query.min_rating}+ star reviews")
        elif filter_query.max_rating:
            summary_parts.append(f"up to {filter_query.max_rating} star reviews")
        
        if filter_query.review_keywords:
            keywords_str = ", ".join(filter_query.review_keywords)
            summary_parts.append(f"containing: {keywords_str}")
        
        if summary_parts:
            filter_desc = " | ".join(summary_parts)
            return f"Showing {filtered_count} of {total_reviews} reviews ({filter_desc})"
        else:
            return f"Showing all {filtered_count} available reviews"

# Example usage and testing
def test_filter_agent():
    """Test the filter agent with various queries"""
    agent = FilterAgent()
    
    test_queries = [
        "Show me 5 star reviews for Pizza Hut",
        "McDonald's reviews with photos",
        "Starbucks ratings above 4 stars",
        "KFC reviews below 3 stars containing food",
        "Show me photos of Burger King",
        "Pizza Hut 3 to 4 star reviews only"
    ]
    
    for query in test_queries:
        result = agent.parse_query(query)
        print(f"Query: {query}")
        print(f"  Restaurant: {result.restaurant_name}")
        print(f"  Filter Type: {result.filter_type}")
        print(f"  Rating Filter: {result.rating_filter}")
        print(f"  Min/Max Rating: {result.min_rating}/{result.max_rating}")
        print(f"  Include Photos: {result.include_photos}")
        print(f"  Keywords: {result.review_keywords}")
        print()

if __name__ == "__main__":
    test_filter_agent()