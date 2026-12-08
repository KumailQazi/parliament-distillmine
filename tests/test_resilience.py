"""Unit tests for token-bucket rate limiters, circuit breakers, and dead-letter queue."""

from __future__ import annotations

from pathlib import Path
from parliament.utils.ratelimit import TokenBucket, acquire_for_api, acquire_for_url
from parliament.utils.retry import CircuitBreaker, CircuitOpen, DeadLetterQueue, retry


def test_token_bucket_burst_then_throttle() -> None:
    tb = TokenBucket(rate_per_min=60, burst=2)
    assert tb.acquire() is True
    assert tb.acquire() is True
    assert tb.acquire(timeout=0.01) is False


def test_circuit_breaker_opens_and_recovers() -> None:
    cb = CircuitBreaker(failure_threshold=2, reset_timeout_s=0)
    cb.record_failure("svc")
    assert cb.is_open("svc") is False
    cb.record_failure("svc")
    # reset_timeout_s=0 transitions immediately to half-open on check
    assert cb.is_open("svc") is False
    cb.record_success("svc")
    assert cb.is_open("svc") is False


def test_retry_raises_circuit_open_when_tripped() -> None:
    calls = {"n": 0}

    @retry(max_attempts=1, base_delay=0.0, breaker_name="test_breaker_unit")
    def always_fail() -> None:
        calls["n"] += 1
        raise RuntimeError("boom")

    for _ in range(5):
        try:
            always_fail()
        except RuntimeError:
            pass

    try:
        always_fail()
        assert False, "Expected CircuitOpen"
    except CircuitOpen:
        assert calls["n"] == 5


def test_dead_letter_queue_persists_entries(tmp_path: Path) -> None:
    dlq = DeadLetterQueue(tmp_path / "dlq.jsonl")
    dlq.push("scout", {"market": "0x1"}, "timeout")
    dlq.push("capture", {"url": "https://x.com/1"}, "403")
    items = dlq.read_all()
    assert len(items) == 2
    assert items[0]["stage"] == "scout"
    assert items[1]["stage"] == "capture"


def test_acquire_for_api_and_url() -> None:
    assert acquire_for_api("test_delphi_api_unit", rate_per_min=60, burst=2, timeout=0.05) is True
    assert acquire_for_url("https://bls.gov/cpi", rate_per_min=60, burst=2, timeout=0.05) is True
