"""Per-domain and per-API token-bucket rate limiter."""

from __future__ import annotations

import threading
import time
from collections import defaultdict
from typing import Dict, Optional
from urllib.parse import urlparse


class TokenBucket:
    def __init__(self, rate_per_min: float, burst: Optional[float] = None) -> None:
        self.rate = rate_per_min / 60.0
        self.capacity = burst if burst is not None else max(rate_per_min, 1.0)
        self._tokens = self.capacity
        self._last = time.monotonic()
        self._lock = threading.Lock()

    def acquire(self, tokens: float = 1.0, timeout: float = 30.0) -> bool:
        deadline = time.monotonic() + timeout
        while True:
            with self._lock:
                now = time.monotonic()
                elapsed = now - self._last
                self._last = now
                self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)
                if self._tokens >= tokens:
                    self._tokens -= tokens
                    return True
                need = (tokens - self._tokens) / self.rate if self.rate > 0 else timeout
            if time.monotonic() + need > deadline:
                return False
            time.sleep(min(need, 0.25))


_buckets: Dict[str, TokenBucket] = defaultdict(lambda: TokenBucket(30, 5))
_lock = threading.Lock()


def bucket_for(key: str, rate_per_min: float = 30, burst: float = 5) -> TokenBucket:
    with _lock:
        if key not in _buckets:
            _buckets[key] = TokenBucket(rate_per_min, burst)
        return _buckets[key]


def acquire_for_url(
    url: str, rate_per_min: float = 20, burst: float = 3, timeout: float = 20.0
) -> bool:
    domain = urlparse(url).netloc.lower() or "unknown"
    return bucket_for(f"domain:{domain}", rate_per_min, burst).acquire(1.0, timeout)


def acquire_for_api(
    name: str = "delphi", rate_per_min: float = 60, burst: float = 10, timeout: float = 20.0
) -> bool:
    return bucket_for(f"api:{name}", rate_per_min, burst).acquire(1.0, timeout)
