import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_auth_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        reg = await client.post("/api/v1/auth/register", json={
            "email": "operator@fleet.com",
            "password": "fleet123",
            "full_name": "Fleet Operator",
            "role": "OPERATOR",
        })
        assert reg.status_code == 201

        login = await client.post("/api/v1/auth/login", json={
            "email": "operator@fleet.com",
            "password": "fleet123",
        })
        assert login.status_code == 200
        assert "access_token" in login.json()
