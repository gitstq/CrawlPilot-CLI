"""
Rate Limiter - Control request rate to avoid overwhelming servers.
"""

import time
from typing import Optional


class RateLimiter:
    """Token bucket rate limiter for controlling request rate."""

    def __init__(self, requests_per_second: float = 1.0,
                 burst: int = 5):
        """Initialize rate limiter.

        Args:
            requests_per_second: Maximum sustained request rate.
            burst: Maximum burst size (tokens).
        """
        self.rate = requests_per_second
        self.burst = burst
        self.tokens = float(burst)
        self.last_time = time.time()
        self._total_waited = 0.0
        self._request_count = 0

    def acquire(self, tokens: int = 1) -> float:
        """Acquire tokens, waiting if necessary.

        Args:
            tokens: Number of tokens to acquire.

        Returns:
            Time waited in seconds.
        """
        now = time.time()
        elapsed = now - self.last_time
        self.last_time = now

        # Refill tokens
        self.tokens = min(self.burst, self.tokens + elapsed * self.rate)

        if self.tokens >= tokens:
            self.tokens -= tokens
            self._request_count += 1
            return 0.0

        # Need to wait
        needed = tokens - self.tokens
        wait_time = needed / self.rate
        time.sleep(wait_time)
        self.tokens = 0
        self.last_time = time.time()
        self._total_waited += wait_time
        self._request_count += 1
        return wait_time

    @property
    def stats(self) -> dict:
        """Return rate limiter statistics."""
        return {
            "request_count": self._request_count,
            "total_waited": round(self._total_waited, 2),
            "avg_wait": round(self._total_waited / max(self._request_count, 1), 3),
            "available_tokens": round(self.tokens, 2),
        }
