from pydantic import BaseModel
from typing import List, Optional
from datetime import time, date

class Restaurant(BaseModel):
    id: str
    name: str
    address: str
    latitude: float
    longitude: float
    cuisine_type: str
    price_range: int
    phone: Optional[str] = None
    opening_hours: Optional[dict] = None
    tags: Optional[List[str]] = None
    description: Optional[str] = None

class Promo(BaseModel):
    id: str
    restaurant_id: str
    title: str
    description: Optional[str] = None
    valid_days: List[str]
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    valid_from: date
    valid_until: date

class RestaurantWithPromos(Restaurant):
    promos: List[Promo] = []

class ChatMessage(BaseModel):
    message: str
    user_location: Optional[dict] = None  # {"latitude": -6.2088, "longitude": 106.8456}

class ChatResponse(BaseModel):
    response: str
    restaurants: Optional[List[RestaurantWithPromos]] = None