import threading
from fastapi import HTTPException
from fastapi.testclient import TestClient
import redis

from app.core import database as dbmod
from app.core.rate_limit import RateLimiter
from app.models import Tenant, Clinic, Branch, User


class _FakePipeline:
    def __init__(self, store: dict[str, int], lock: threading.Lock):
        self._store = store
        self._lock = lock
        self._ops: list[tuple[str, str]] = []

    def incr(self, key: str):
        self._ops.append(("incr", key))
        return self

    def expire(self, key: str, seconds: int, nx: bool = False):
        self._ops.append(("expire", key))
        return self

    def execute(self):
        results = []
        with self._lock:
            for op, key in self._ops:
                if op == "incr":
                    self._store[key] = self._store.get(key, 0) + 1
                    results.append(self._store[key])
                elif op == "expire":
                    results.append(True)
        return results


class _FakeRedis:
    def __init__(self):
        self.store: dict[str, int] = {}
        self.lock = threading.Lock()

    def pipeline(self):
        return _FakePipeline(self.store, self.lock)


class _BrokenRedis:
    def pipeline(self):
        raise redis.exceptions.ConnectionError("redis down")


def test_redis_rate_limiter_enforces_limit_and_concurrency():
    fake = _FakeRedis()
    limiter = RateLimiter(backend="redis", fail_closed=True, redis_client=fake)
    results: list[int] = []
    lock = threading.Lock()

    def worker():
        try:
            limiter.check("login:concurrent@example.com", limit=5, window_seconds=60)
            with lock:
                results.append(200)
        except HTTPException as exc:
            with lock:
                results.append(exc.status_code)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert results.count(200) == 5
    assert results.count(429) == 3


def test_redis_rate_limiter_fails_closed_when_unavailable():
    limiter = RateLimiter(backend="redis", fail_closed=True, redis_client=_BrokenRedis())
    try:
        limiter.check("login:user@example.com", limit=5, window_seconds=60)
        assert False, "Expected HTTPException 503"
    except HTTPException as exc:
        assert exc.status_code == 503


def test_redis_rate_limiter_fail_open_only_when_explicit():
    limiter = RateLimiter(backend="redis", fail_closed=False, redis_client=_BrokenRedis())
    limiter.check("login:user@example.com", limit=5, window_seconds=60)


def test_cookie_auth_csrf_and_logout(client: TestClient):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Cookie User",
            "email": "cookie@example.com",
            "password": "password123",
            "tenant_name": "Cookie Clinic",
            "preferred_language": "en",
        },
    )
    assert r.status_code == 201
    assert "access_token" in r.cookies
    assert "csrf_token" in r.cookies
    csrf_token = r.cookies["csrf_token"]

    # /me works via HttpOnly cookie without Authorization header
    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    tenant_id = me.json()["tenant_id"]

    # State-changing request with cookie but WITHOUT CSRF header is rejected (403)
    bad = client.post(f"/api/v1/tenants/{tenant_id}/clinics", json={"name": "No CSRF"})
    assert bad.status_code == 403

    # State-changing request with cookie AND matching CSRF header succeeds (201)
    good = client.post(
        f"/api/v1/tenants/{tenant_id}/clinics",
        json={"name": "With CSRF"},
        headers={"X-CSRF-Token": csrf_token},
    )
    assert good.status_code == 201

    # Logout clears cookies (requires CSRF header when cookie-authenticated)
    out = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf_token})
    assert out.status_code == 200

    # Subsequent /me fails with 401
    after = client.get("/api/v1/auth/me")
    assert after.status_code == 401


def test_registration_atomicity_on_duplicate_email(client: TestClient):
    r1 = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "First User",
            "email": "atomic@example.com",
            "password": "password123",
            "tenant_name": "Atomic Clinic",
            "preferred_language": "en",
        },
    )
    assert r1.status_code == 201

    # Attempt duplicate registration with a DIFFERENT tenant name
    r2 = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Second User",
            "email": "atomic@example.com",
            "password": "password123",
            "tenant_name": "Orphaned Clinic",
            "preferred_language": "en",
        },
    )
    assert r2.status_code == 409

    db = dbmod.SessionLocal()
    try:
        assert db.query(Tenant).filter(Tenant.name == "Orphaned Clinic").count() == 0
        assert db.query(Clinic).filter(Clinic.name == "Orphaned Clinic Clinic").count() == 0
        assert db.query(Branch).count() == 1
        assert db.query(User).count() == 1
    finally:
        db.close()
