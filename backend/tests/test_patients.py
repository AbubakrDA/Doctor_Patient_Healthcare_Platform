from fastapi.testclient import TestClient


def _register(client: TestClient, email: str, tenant: str) -> str:
    r = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Doctor Owner",
            "email": email,
            "password": "password123",
            "tenant_name": tenant,
            "preferred_language": "en",
        },
    )
    assert r.status_code == 201, r.text
    return r.json()["access_token"]


def test_patient_crud_and_search(client: TestClient):
    token = _register(client, "doc1@example.com", "Clinic One")
    headers = {"Authorization": f"Bearer {token}"}

    # Create
    r = client.post(
        "/api/v1/patients",
        json={"first_name": "Sara", "last_name": "Hassan", "phone": "+201001234567", "mrn": "MRN-1001"},
        headers=headers,
    )
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    assert r.json()["mrn"] == "MRN-1001"

    # List & Search
    lst = client.get("/api/v1/patients?q=Sara", headers=headers)
    assert lst.status_code == 200
    assert len(lst.json()) == 1

    # Get
    get_r = client.get(f"/api/v1/patients/{pid}", headers=headers)
    assert get_r.status_code == 200
    assert get_r.json()["first_name"] == "Sara"

    # Update
    upd = client.patch(f"/api/v1/patients/{pid}", json={"blood_type": "O+"}, headers=headers)
    assert upd.status_code == 200
    assert upd.json()["blood_type"] == "O+"

    # Soft delete
    del_r = client.delete(f"/api/v1/patients/{pid}", headers=headers)
    assert del_r.status_code == 200
    assert del_r.json()["is_active"] is False

    # Excluded from default list
    lst2 = client.get("/api/v1/patients", headers=headers)
    assert lst2.status_code == 200
    assert len(lst2.json()) == 0


def test_patient_tenant_isolation_and_duplicate_mrn(client: TestClient):
    t1 = _register(client, "t1@example.com", "Tenant 1")
    t2 = _register(client, "t2@example.com", "Tenant 2")
    h1 = {"Authorization": f"Bearer {t1}"}
    h2 = {"Authorization": f"Bearer {t2}"}

    r1 = client.post(
        "/api/v1/patients",
        json={"first_name": "Ali", "last_name": "Omar", "mrn": "MRN-SHARED"},
        headers=h1,
    )
    assert r1.status_code == 201
    pid = r1.json()["id"]

    # Duplicate MRN in same tenant -> 409
    dup = client.post(
        "/api/v1/patients",
        json={"first_name": "Dup", "last_name": "Omar", "mrn": "MRN-SHARED"},
        headers=h1,
    )
    assert dup.status_code == 409

    # Same MRN in different tenant -> 201
    r2 = client.post(
        "/api/v1/patients",
        json={"first_name": "Mona", "last_name": "Adel", "mrn": "MRN-SHARED"},
        headers=h2,
    )
    assert r2.status_code == 201

    # Tenant 2 cannot access Tenant 1's patient
    cross = client.get(f"/api/v1/patients/{pid}", headers=h2)
    assert cross.status_code == 404


def test_emergency_contacts_and_consents(client: TestClient):
    token = _register(client, "ec@example.com", "EC Clinic")
    headers = {"Authorization": f"Bearer {token}"}

    p = client.post("/api/v1/patients", json={"first_name": "Nour", "last_name": "Ali"}, headers=headers)
    assert p.status_code == 201
    pid = p.json()["id"]

    ec = client.post(
        f"/api/v1/patients/{pid}/emergency-contacts",
        json={"name": "Khaled Ali", "relationship_type": "Father", "phone": "+201009998887", "is_primary": True},
        headers=headers,
    )
    assert ec.status_code == 201

    ecs = client.get(f"/api/v1/patients/{pid}/emergency-contacts", headers=headers)
    assert ecs.status_code == 200
    assert len(ecs.json()) == 1

    c = client.post(
        f"/api/v1/patients/{pid}/consents",
        json={"consent_type": "treatment", "granted": True, "notes": "Signed at desk"},
        headers=headers,
    )
    assert c.status_code == 201

    cs = client.get(f"/api/v1/patients/{pid}/consents", headers=headers)
    assert cs.status_code == 200
    assert len(cs.json()) == 1
