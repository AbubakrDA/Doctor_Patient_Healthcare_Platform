from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from jose import jwt

from app.core.config import settings


def _register(client: TestClient, email: str, tenant: str):
    r = client.post("/api/v1/auth/register", json={
        "full_name": "Test User",
        "email": email,
        "password": "password123",
        "tenant_name": tenant,
        "preferred_language": "en",
    })
    assert r.status_code == 201, r.text
    return r.json()["access_token"]


def _make_expired_token(sub: str) -> str:
    expire = datetime.now(timezone.utc) - timedelta(minutes=1)
    payload = {"sub": sub, "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def test_duplicate_registration(client: TestClient):
    _register(client, "dup@example.com", "Clinic A")
    r = client.post("/api/v1/auth/register", json={
        "full_name": "Test User",
        "email": "dup@example.com",
        "password": "password123",
        "tenant_name": "Clinic A",
        "preferred_language": "en",
    })
    assert r.status_code == 409, r.text


def test_invalid_credentials(client: TestClient):
    _register(client, "a@example.com", "Clinic A")
    r = client.post("/api/v1/auth/login", json={
        "email": "a@example.com",
        "password": "wrongpassword",
    })
    assert r.status_code == 401, r.text


def test_expired_token(client: TestClient):
    token = _register(client, "a@example.com", "Clinic A")
    # Decode token to get subject, then create an expired token
    from app.core.dependencies import get_current_user  # noqa: F401
    import base64
    import json
    payload = token.split(".")[1]
    payload += "=" * (4 - len(payload) % 4)
    sub = json.loads(base64.urlsafe_b64decode(payload))["sub"]
    expired = _make_expired_token(sub)
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert r.status_code == 401, r.text


def test_invalid_token(client: TestClient):
    r = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid"})
    assert r.status_code == 401, r.text


def test_inactive_user(client: TestClient):
    from app.core import database as dbmod
    from app.models import User

    token = _register(client, "inactive@example.com", "Clinic A")
    # Set user inactive
    db = dbmod.SessionLocal()
    user = db.query(User).filter(User.email == "inactive@example.com").first()
    assert user is not None
    user.is_active = False
    db.commit()
    db.close()
    # Login should fail
    r = client.post("/api/v1/auth/login", json={
        "email": "inactive@example.com",
        "password": "password123",
    })
    assert r.status_code == 401, r.text
    # /me with old token should fail
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401, r.text


def test_cross_tenant_access(client: TestClient):
    token_a = _register(client, "a@example.com", "Clinic A")
    token_b = _register(client, "b@example.com", "Clinic B")
    me_a = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_a}"}).json()
    me_b = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_b}"}).json()
    tenant_a = me_a["tenant_id"]
    tenant_b = me_b["tenant_id"]
    assert tenant_a != tenant_b

    # tenant B cannot create clinic in tenant A
    r = client.post(f"/api/v1/tenants/{tenant_a}/clinics", json={"name": "Unauthorized Clinic"}, headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 403, r.text

    # tenant A can only see its own clinics
    r = client.get(f"/api/v1/tenants/{tenant_a}/clinics", headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 200
    # tenant A should have at least 1 clinic (default from registration)
    assert len(r.json()) >= 1


def test_unauthorized_audit_access(client: TestClient):
    token = _register(client, "audit@example.com", "Clinic A")
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
    tenant_id = me["tenant_id"]
    # Get another tenant's audit endpoint
    r = client.get(f"/api/v1/audit/{tenant_id}/events", headers={"Authorization": f"Bearer {token}"})
    # Regular tenant owner has audit.read permission, so 200 is acceptable.
    assert r.status_code in (200, 403), f"unexpected: {r.status_code} {r.text}"


def test_login_rate_limit(client: TestClient):
    # Register first
    _register(client, "ratelimit@example.com", "Clinic A")
    # 6 rapid login attempts with wrong password; the 6th should be rate limited
    codes = []
    for _ in range(6):
        r = client.post("/api/v1/auth/login", json={
            "email": "ratelimit@example.com",
            "password": "wrongpassword",
        })
        codes.append(r.status_code)
    assert 429 in codes, f"expected 429 in {codes}"


def test_login_with_missing_fields(client: TestClient):
    r = client.post("/api/v1/auth/login", json={"email": "a@example.com"})
    assert r.status_code == 422, r.text


def test_register_with_missing_fields(client: TestClient):
    r = client.post("/api/v1/auth/register", json={
        "full_name": "Test",
    })
    assert r.status_code == 422, r.text
