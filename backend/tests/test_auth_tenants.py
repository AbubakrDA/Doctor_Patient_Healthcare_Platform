import uuid

from fastapi.testclient import TestClient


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


def test_register_login_me(client: TestClient):
    token = _register(client, "a@example.com", "Clinic A")
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "a@example.com"


def test_tenant_isolation_clinics(client: TestClient):
    token_a = _register(client, "a@example.com", "Clinic A")
    token_b = _register(client, "b@example.com", "Clinic B")

    # get tenant ids
    me_a = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_a}"}).json()
    me_b = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_b}"}).json()
    tenant_a = me_a["tenant_id"]
    tenant_b = me_b["tenant_id"]
    assert tenant_a != tenant_b

    # create clinic in tenant A
    r = client.post(f"/api/v1/tenants/{tenant_a}/clinics", json={"name": "Branch Clinic"}, headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 201

    # tenant B cannot access tenant A clinics (403)
    r = client.get(f"/api/v1/tenants/{tenant_a}/clinics", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 403

    # tenant B sees no clinics in A? listing own tenant empty initially but access allowed
    r = client.get(f"/api/v1/tenants/{tenant_b}/clinics", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 200
    assert len(r.json()) == 1
