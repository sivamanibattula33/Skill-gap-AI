"""Redis cache for job embeddings and optional session data."""
import json
from typing import Any, Optional

from app.config import get_settings
from app.utils.exceptions import CacheError

_redis = None


def _get_redis():
    global _redis
    if _redis is None:
        try:
            import redis.asyncio as redis
            _redis = redis.from_url(
                get_settings().redis_url,
                decode_responses=True,
            )
        except Exception as e:
            raise CacheError(f"Redis connection failed: {e}") from e
    return _redis


async def get_cache(key: str) -> Optional[str]:
    """Get value by key. Returns None if missing or on error."""
    try:
        r = _get_redis()
        return await r.get(key)
    except Exception:
        return None


async def set_cache(key: str, value: str, ttl_seconds: Optional[int] = None) -> None:
    """Set key=value with optional TTL."""
    try:
        r = _get_redis()
        ttl = ttl_seconds or get_settings().cache_ttl_seconds
        await r.set(key, value, ex=ttl)
    except Exception:
        pass  # non-fatal


async def get_json(key: str) -> Optional[Any]:
    """Get and JSON-decode value."""
    raw = await get_cache(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


async def set_json(key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
    """JSON-encode and set."""
    await set_cache(key, json.dumps(value), ttl_seconds=ttl_seconds)
