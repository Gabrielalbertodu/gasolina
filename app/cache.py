from datetime import datetime, timedelta
from functools import wraps
from typing import Callable


_cache: dict[str, tuple[datetime, object]] = {}


def ttl_cache(seconds: int) -> Callable:
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{func.__module__}.{func.__name__}:{args}:{sorted(kwargs.items())}"
            cached = _cache.get(key)
            if cached and datetime.now() - cached[0] < timedelta(seconds=seconds):
                return cached[1]
            value = func(*args, **kwargs)
            _cache[key] = (datetime.now(), value)
            return value

        return wrapper

    return decorator
