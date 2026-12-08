"""Retry with exponential backoff, circuit breaker, and JSONL Dead Letter Queue."""

from __future__ import annotations

import functools
import json
import random
import threading
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


class CircuitOpen(Exception):
    """Raised when a circuit breaker is open for a resource."""


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, reset_timeout_s: int = 60) -> None:
        self.failure_threshold = failure_threshold
        self.reset_timeout_s = reset_timeout_s
        self._state: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {"failures": 0, "opened_at": None}
        )
        self._lock = threading.Lock()

    def is_open(self, key: str) -> bool:
        with self._lock:
            st = self._state[key]
            if st["opened_at"] is None:
                return False
            if datetime.now(timezone.utc) - st["opened_at"] >= timedelta(
                seconds=self.reset_timeout_s
            ):
                st["opened_at"] = None
                st["failures"] = self.failure_threshold - 1
                return False
            return True

    def record_success(self, key: str) -> None:
        with self._lock:
            self._state[key] = {"failures": 0, "opened_at": None}

    def record_failure(self, key: str) -> None:
        with self._lock:
            st = self._state[key]
            st["failures"] += 1
            if st["failures"] >= self.failure_threshold:
                st["opened_at"] = datetime.now(timezone.utc)


_breakers: Dict[str, CircuitBreaker] = {
    "playwright": CircuitBreaker(failure_threshold=5, reset_timeout_s=120),
    "delphi_api": CircuitBreaker(failure_threshold=5, reset_timeout_s=60),
    "llm": CircuitBreaker(failure_threshold=8, reset_timeout_s=90),
}


def breaker(name: str) -> CircuitBreaker:
    return _breakers.setdefault(name, CircuitBreaker())


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 20.0,
    jitter: bool = True,
    breaker_name: Optional[str] = None,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            cb = breaker(breaker_name) if breaker_name else None
            if cb and breaker_name and cb.is_open(breaker_name):
                raise CircuitOpen(f"circuit open for {breaker_name}")

            last_exc: Optional[Exception] = None
            for attempt in range(1, max_attempts + 1):
                try:
                    result = fn(*args, **kwargs)
                    if cb and breaker_name:
                        cb.record_success(breaker_name)
                    return result
                except Exception as exc:
                    last_exc = exc
                    if cb and breaker_name:
                        cb.record_failure(breaker_name)
                    if attempt == max_attempts:
                        break
                    delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
                    if jitter:
                        delay *= 0.5 + random.random()
                    time.sleep(delay)
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


class DeadLetterQueue:
    """Persist failed stage items to JSONL so nothing is silently lost."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def push(self, stage: str, payload: Dict[str, Any], error: str) -> None:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": stage,
            "error": error,
            "payload": payload,
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def read_all(self) -> List[Dict[str, Any]]:
        if not self.path.exists():
            return []
        out: List[Dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out
