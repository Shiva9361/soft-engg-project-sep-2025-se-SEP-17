import pytest

@pytest.mark.anyio
async def test_root_endpoint(client):
    resp = await client.get("/")
    assert resp.status_code == 200
    assert resp.json().get("message") == "FastAPI Banking Project is Running"
    
    
@pytest.mark.anyio
async def test_create_user(client):
    payload = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "TestPass@123!"
    }
    resp = await client.post("/users/", json=payload, follow_redirects=True)
    # Accept 201 Created or 400 if email already exists (tests may run repeatedly)
    if resp.status_code == 400:
        body = resp.json()
        assert body.get("detail") == "Email already registered"
        return

    assert resp.status_code in (200, 201)
    data = resp.json()
    assert "userId" in data or "username" in data