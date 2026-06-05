"""
Simple in-memory cache for market data
"""
import logging
from datetime import datetime, timedelta
from typing import Any, Optional
from threading import Lock

logger = logging.getLogger(__name__)


class DataCache:
    """Thread-safe in-memory cache"""

    def __init__(self, ttl: int = 1800):
        """
        Initialize cache

        Args:
            ttl: Time to live in seconds (default: 30 minutes)
        """
        self.ttl = ttl
        self._cache = {}
        self._lock = Lock()

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache

        Args:
            key: Cache key

        Returns:
            Cached value or None if expired/not found
        """
        with self._lock:
            if key not in self._cache:
                return None

            entry = self._cache[key]
            if datetime.now() > entry['expires']:
                # Cache expired
                del self._cache[key]
                logger.debug(f"Cache expired for key: {key}")
                return None

            logger.debug(f"Cache hit for key: {key}")
            return entry['value']

    def set(self, key: str, value: Any) -> None:
        """
        Set value in cache

        Args:
            key: Cache key
            value: Value to cache
        """
        with self._lock:
            self._cache[key] = {
                'value': value,
                'expires': datetime.now() + timedelta(seconds=self.ttl),
                'created': datetime.now()
            }
            logger.debug(f"Cached value for key: {key}")

    def delete(self, key: str) -> None:
        """Delete key from cache"""
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                logger.debug(f"Deleted cache key: {key}")

    def clear(self) -> None:
        """Clear all cache"""
        with self._lock:
            self._cache.clear()
            logger.info("Cache cleared")

    def get_stats(self) -> dict:
        """Get cache statistics"""
        with self._lock:
            total = len(self._cache)
            expired = sum(1 for entry in self._cache.values()
                         if datetime.now() > entry['expires'])

            return {
                'total_entries': total,
                'active_entries': total - expired,
                'expired_entries': expired
            }
