import time
from collections import defaultdict
from fastapi import HTTPException, status


class RateLimiter:
    """Simple in-memory rate limiter (per-process). Production should use Redis."""

    def __init__(self):
        self._buckets: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str, limit: int = 5, window_seconds: int = 60) -> None:
        now = time.time()
        bucket = self._buckets[key]
        # prune old
        self._buckets[key] = [t for t in bucket if now - t < window_seconds]
        if len(self._buckets[key]) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many attempts. Please try again later.",
                headers={"Retry-After": str(window_seconds)},
            )
        self._buckets[key].append(now)


rate_limiter = RateLimiter()
