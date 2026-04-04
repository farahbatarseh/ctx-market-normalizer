import json
import threading
import time
from functools import wraps


class _TTLCacheStore:
    def __init__(self):
        self._data = {}
        self._lock = threading.Lock()

    def get(self, key):
        now = time.time()
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return None

            expires_at, value = item
            if now >= expires_at:
                self._data.pop(key, None)
                return None

            return value

    def set(self, key, value, ttl_seconds: int):
        expires_at = time.time() + ttl_seconds
        with self._lock:
            self._data[key] = (expires_at, value)


_CACHE = _TTLCacheStore()


def _make_key(func_name: str, args: tuple, kwargs: dict) -> str:
    payload = {
        "func": func_name,
        "args": args,
        "kwargs": sorted(kwargs.items(), key=lambda x: x[0]),
    }
    return json.dumps(payload, sort_keys=True, default=str)


def ttl_cache(ttl_seconds: int):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = _make_key(func.__qualname__, args, kwargs)
            cached = _CACHE.get(key)
            if cached is not None:
                return cached

            value = func(*args, **kwargs)
            _CACHE.set(key, value, ttl_seconds)
            return value

        return wrapper

    return decorator