"""
Caching system to reduce token usage by storing previous results.
Supports in-memory and persistent cache with TTL (time-to-live).
"""

import json
import hashlib
from datetime import datetime, timedelta
from typing import Any, Optional, Dict
import os


class CacheManager:
    """Manages caching for research queries, web searches, and LLM responses."""
    
    def __init__(self, cache_dir: str = ".cache", ttl_hours: int = 24):
        """
        Initialize cache manager.
        
        Args:
            cache_dir: Directory to store cache files
            ttl_hours: Time-to-live for cache entries in hours
        """
        self.cache_dir = cache_dir
        self.ttl = timedelta(hours=ttl_hours)
        self.memory_cache: Dict[str, Dict[str, Any]] = {}
        
        # Create cache directory if it doesn't exist
        os.makedirs(cache_dir, exist_ok=True)
    
    def _generate_key(self, prefix: str, content: str) -> str:
        """Generate consistent cache key from content."""
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        return f"{prefix}_{content_hash}"
    
    def _get_cache_file(self, key: str) -> str:
        """Get full path to cache file."""
        return os.path.join(self.cache_dir, f"{key}.json")
    
    def _is_expired(self, timestamp: float) -> bool:
        """Check if cache entry has expired."""
        entry_time = datetime.fromtimestamp(timestamp)
        return datetime.now() - entry_time > self.ttl
    
    def get(self, prefix: str, content: str) -> Optional[Any]:
        """
        Retrieve cached result if available and not expired.
        
        Args:
            prefix: Cache key prefix (e.g., "query", "web_search", "llm")
            content: Content to cache key from
            
        Returns:
            Cached result or None if not found/expired
        """
        key = self._generate_key(prefix, content)
        
        # Check memory cache first (faster)
        if key in self.memory_cache:
            entry = self.memory_cache[key]
            if not self._is_expired(entry["timestamp"]):
                return entry["data"]
            else:
                del self.memory_cache[key]
        
        # Check disk cache
        cache_file = self._get_cache_file(key)
        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r") as f:
                    entry = json.load(f)
                    if not self._is_expired(entry["timestamp"]):
                        # Load to memory cache
                        self.memory_cache[key] = entry
                        return entry["data"]
                    else:
                        os.remove(cache_file)
            except Exception as e:
                print(f"Error reading cache file: {e}")
        
        return None
    
    def set(self, prefix: str, content: str, data: Any) -> None:
        """
        Store result in cache.
        
        Args:
            prefix: Cache key prefix
            content: Content to cache key from
            data: Data to cache
        """
        key = self._generate_key(prefix, content)
        entry = {
            "timestamp": datetime.now().timestamp(),
            "data": data,
            "prefix": prefix
        }
        
        # Store in memory cache
        self.memory_cache[key] = entry
        
        # Store in disk cache
        cache_file = self._get_cache_file(key)
        try:
            with open(cache_file, "w") as f:
                json.dump(entry, f)
        except Exception as e:
            print(f"Error writing cache file: {e}")
    
    def clear_expired(self) -> int:
        """Remove expired cache entries. Returns count of deleted entries."""
        deleted = 0
        
        # Clear expired memory cache
        expired_keys = [
            key for key, entry in self.memory_cache.items()
            if self._is_expired(entry["timestamp"])
        ]
        for key in expired_keys:
            del self.memory_cache[key]
            deleted += 1
        
        # Clear expired disk cache
        if os.path.exists(self.cache_dir):
            for filename in os.listdir(self.cache_dir):
                filepath = os.path.join(self.cache_dir, filename)
                try:
                    with open(filepath, "r") as f:
                        entry = json.load(f)
                        if self._is_expired(entry["timestamp"]):
                            os.remove(filepath)
                            deleted += 1
                except Exception:
                    pass
        
        return deleted
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        memory_count = len(self.memory_cache)
        disk_count = 0
        
        if os.path.exists(self.cache_dir):
            disk_count = len([f for f in os.listdir(self.cache_dir) if f.endswith(".json")])
        
        return {
            "memory_entries": memory_count,
            "disk_entries": disk_count,
            "total": memory_count + disk_count
        }
    
    def clear_all(self) -> None:
        """Clear all cache entries."""
        self.memory_cache.clear()
        
        if os.path.exists(self.cache_dir):
            for filename in os.listdir(self.cache_dir):
                try:
                    os.remove(os.path.join(self.cache_dir, filename))
                except Exception:
                    pass


# Global cache instance
_cache_instance: Optional[CacheManager] = None


def get_cache() -> CacheManager:
    """Get or create global cache instance."""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = CacheManager()
    return _cache_instance
