import time
from collections import defaultdict
from typing import Any

from fastapi import HTTPException, status
import redis

from app.core.config import settings


class RateLimiter:
    """Configurable rate limiter supporting in-memory (dev/test) and Redis (distributed)."""

    def __init__(
        self,
        backend: str | None = None,
        redis_url: str | None = None,
        fail_closed: bool | None = None,
        redis_client: Any | None = None,
    ):
        self._backend = (backend or settings.RATE_LIMIT_BACKEND).lower()
        self._redis_url = redis_url or settings.REDIS_URL
        self._fail_closed = settings.RATE_LIMIT_FAIL_CLOSED if fail_closed is None else fail_closed
        self._redis_client = redis_client
        self._buckets: dict[str, list[float]] = defaultdict(list)

    def _get_redis(self) -> Any:
        if self._redis_client is None:
            self._redis_client = redis.Redis.from_url(
                self._redis_url,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
        return self._redis_client

    def _check_memory(self, key: str, limit: int, window_seconds: int) -> None:
        now = time.time()
        bucket = [t for t in self._buckets.get(key, []) if now - t < window_seconds]
        if not bucket:
            self._buckets.pop(key, None)
        if len(bucket) >= limit:
            self._buckets[key] = bucket
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many attempts. Please try again later.",
                headers={"Retry-After": str(window_seconds)},
            )
        bucket.append(now)
        self._buckets[key] = bucket

    def _check_redis(self, key: str, limit: int, window_seconds: int) -> None:
        redis_key = f"ratelimit:{key}"
        try:
            client = self._get_redis()
            pipe = client.pipeline()
            pipe.incr(redis_key)
            pipe.expire(redis_key, window_seconds, nx=True)
            count, _ = pipe.execute()
            if int(count) > limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many attempts. Please try again later.",
                    headers={"Retry-After": str(window_seconds)},
                )
        except HTTPException:
            raise
        except Exception as exc:
            if self._fail_closed:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Rate limiting service unavailable.",
                ) from exc

    def check(self, key: str, limit: int = 5, window_seconds: int = 60) -> None:
        if self._backend == "redis":
            self._check_redis(key, limit, window_seconds)
        else:
            self._check_memory(key, limit, window_seconds)


rate_limiter = RateLimiter()
