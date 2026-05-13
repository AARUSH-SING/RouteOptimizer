from django.core.cache import caches


class CacheService:
    cache = caches["default"]

    @classmethod
    def get(cls, key: str):
        return cls.cache.get(key)

    @classmethod
    def set(cls, key: str, value, timeout: int = 3600):
        cls.cache.set(key, value, timeout)

    @classmethod
    def route_cache_key(cls, start_lat: float, start_lon: float, end_lat: float, end_lon: float) -> str:
        return f"route:{start_lat:.6f}:{start_lon:.6f}:{end_lat:.6f}:{end_lon:.6f}"

    @classmethod
    def geocode_cache_key(cls, location: str) -> str:
        normalized = location.strip().lower()
        return f"geocode:{normalized}"
