"""Search service combining semantic and graph-based search."""

from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer

from src.db.postgres_client import db
from src.db.neo4j_client import neo4j_client
from src.db.redis_client import redis_client
from decimal import Decimal
from src.config import CACHE_TTL


def serialize(obj):
    """Convert non-JSON-serializable types."""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Type {type(obj)} not serializable")


class SearchService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def semantic_search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search products using semantic similarity with Redis caching."""
        cache_key = f"search:{query}:{limit}"
        cached = redis_client.get_json(cache_key)
        if cached:
            print("Cache hit!")
            return cached

        query_embedding = self.model.encode(query)

        with db.get_cursor() as cursor:
            cursor.execute(
                """
                SELECT p.*,
                       1 - (pe.description_embedding <=> %s::vector) as similarity
                FROM products p
                JOIN product_embeddings pe ON p.id = pe.product_id
                ORDER BY pe.description_embedding <=> %s::vector
                LIMIT %s;
                """,
                (query_embedding.tolist(), query_embedding.tolist(), limit),
            )
            results = [dict(row) for row in cursor.fetchall()]

        import json
        redis_client.client.setex(cache_key, CACHE_TTL, json.dumps(results, default=serialize))
        return results

    def recommend(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get product recommendations for a user via Neo4j."""
        cache_key = f"recommend:{user_id}:{limit}"
        cached = redis_client.get_json(cache_key)
        if cached:
            print("Cache hit!")
            return cached

        recs = neo4j_client.get_recommendations(user_id, limit=limit)
        if not recs:
            return []

        product_ids = [r["product_id"] for r in recs]

        with db.get_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM products WHERE id = ANY(%s)",
                (product_ids,)
            )
            results = [dict(row) for row in cursor.fetchall()]

        import json
        redis_client.client.setex(cache_key, CACHE_TTL, json.dumps(results, default=serialize))
        return results


# Singleton instance


# Singleton instance
search_service = SearchService()