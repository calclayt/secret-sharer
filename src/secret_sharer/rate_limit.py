import os
import time
from collections import Counter
from collections.abc import Callable
from threading import Lock

from fastapi import HTTPException, Request


def client_ip(request: Request) -> str:
    header_name = os.environ.get("CLIENT_IP_HEADER")
    if header_name:
        value = request.headers.get(header_name)
        if value:
            return value
    return request.client.host if request.client else "unknown"


class RateLimiter:
    def __init__(
        self,
        limit: int,
        window_seconds: int = 60,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._lock = Lock()
        self.reset()

    def reset(self) -> None:
        self._counts = Counter()
        self._window_start = self._clock()

    def allow(self, key: str) -> bool:
        with self._lock:
            if self._clock() - self._window_start >= self.window_seconds:
                self.reset()
            self._counts[key] += 1
            return self._counts[key] <= self.limit

    def __call__(self, request: Request) -> None:
        key = client_ip(request)
        if not self.allow(key):
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again in a minute.",
                headers={"Retry-After": str(self.window_seconds)},
            )
