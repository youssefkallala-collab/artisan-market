"""Redis connection and utilities."""

import redis
import json
from typing import Optional, Any
from src.config import REDIS_CONFIG, CACHE_TTL, CART_TTL

class RedisClient:
    def __init__(self):
        self.client = redis.Redis(**REDIS_CONFIG)

    def get_json(self, key: str) -> Optional[Any]:
        """Get JSON data from Redis."""
        data = self.client.get(key)
        return json.loads(data) if data else None

    def set_json(self, key: str, value: Any, ttl: int = CACHE_TTL) -> bool:
        """Set JSON data in Redis with TTL."""
        return self.client.setex(key, ttl, json.dumps(value))

    def add_to_cart(self, user_id: str, product_id: str, quantity: int):
        """Add item to user's cart."""
        cart_key = f"cart:{user_id}"
        self.client.hincrby(cart_key, product_id, quantity)
        self.client.expire(cart_key, CART_TTL)

    def get_cart(self, user_id: str) -> dict:
        """Get all items in a user's cart."""
        cart_key = f"cart:{user_id}"
        return self.client.hgetall(cart_key)

    def remove_from_cart(self, user_id: str, product_id: str):
        """Remove an item from the cart."""
        cart_key = f"cart:{user_id}"
        self.client.hdel(cart_key, product_id)

    def clear_cart(self, user_id: str):
        """Clear all items from a user's cart."""
        self.client.delete(f"cart:{user_id}")

    def rate_limit_check(self, user_id: str, endpoint: str) -> bool:
        """Check if user has exceeded rate limit. Returns True if allowed."""
        from src.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW
        rate_key = f"rate:{user_id}:{endpoint}"
        count = self.client.incr(rate_key)
        if count == 1:
            self.client.expire(rate_key, RATE_LIMIT_WINDOW)
        return count <= RATE_LIMIT_REQUESTS


# Singleton instance
redis_client = RedisClient()
