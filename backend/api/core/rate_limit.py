#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
In-Memory Sliding Window Rate Limiter
=====================================
Protects expensive inference endpoints against burst abuse without external dependencies.
"""

from collections import deque
import threading
import time
from typing import Deque, Dict, Tuple


class SlidingWindowRateLimiter:
    """Thread-safe sliding-window per-key rate limiter."""

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str, max_requests: int, window_seconds: int) -> Tuple[bool, int]:
        """
        Records a request for `key` if within quota.
        Returns (allowed, retry_after_seconds).
        """
        now = time.monotonic()
        cutoff = now - float(window_seconds)

        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = deque()
                self._buckets[key] = bucket

            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= max_requests:
                retry_after = max(1, int(bucket[0] + window_seconds - now) + 1)
                return False, retry_after

            bucket.append(now)
            return True, 0

    def reset(self) -> None:
        """Clears all rate-limit buckets (useful for tests)."""
        with self._lock:
            self._buckets.clear()

