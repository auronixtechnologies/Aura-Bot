import os
import json
import hashlib
import asyncio
import redis
from typing import Optional, Any

redis_host = os.getenv("REDIS_HOST", "127.0.0.1")
redis_port = os.getenv("REDIS_PORT", "6379")

try:
    redis_client = redis.Redis(
        host=redis_host,
        port=int(redis_port),
        db=0,
        decode_responses=True,
        socket_timeout=2
    )
except Exception as e:
    print(f"[CacheService] Redis connection failed: {str(e)}")
    redis_client = None

class CacheService:
    @classmethod
    def get_cache_key(cls, tenant_id: int, query: str) -> str:
        cleaned = query.strip().lower()
        query_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        return f"chat_cache:{tenant_id}:{query_hash}"

    @classmethod
    async def get_response(cls, tenant_id: int, query: str) -> Optional[dict]:
        """
        Retrieves a cached response payload for the query and tenant.
        Returns None if not found or if Redis is unavailable.
        """
        if redis_client is None:
            return None
        
        loop = asyncio.get_event_loop()
        def _get():
            try:
                key = cls.get_cache_key(tenant_id, query)
                val = redis_client.get(key)
                if val:
                    return json.loads(val)
            except Exception as ex:
                print(f"[CacheService] Redis GET error: {str(ex)}")
            return None

        try:
            return await loop.run_in_executor(None, _get)
        except Exception:
            return None

    @classmethod
    async def set_response(cls, tenant_id: int, query: str, payload: dict, ttl: int = 86400) -> None:
        """
        Caches a response payload with a 24-hour TTL.
        """
        if redis_client is None:
            return

        loop = asyncio.get_event_loop()
        def _set():
            try:
                key = cls.get_cache_key(tenant_id, query)
                redis_client.setex(key, ttl, json.dumps(payload))
            except Exception as ex:
                print(f"[CacheService] Redis SETEX error: {str(ex)}")

        try:
            await loop.run_in_executor(None, _set)
        except Exception:
            pass
