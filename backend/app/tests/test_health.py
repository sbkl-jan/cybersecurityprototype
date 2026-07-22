import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_root_endpoint():
    """Verify that root endpoint responds with API metadata details."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to SentinelAI - CNI Cyber Resilience API Dashboard"
    assert "version" in response.json()

@pytest.mark.asyncio
async def test_health_endpoint_healthy(monkeypatch):
    """Test health endpoint returning healthy (200) when all databases are online."""
    async def mock_true():
        return True, 5.23
    
    # Mocking database checkers to return online
    monkeypatch.setattr("app.main.check_postgres_connection", mock_true)
    monkeypatch.setattr("app.main.check_mongodb_connection", mock_true)
    monkeypatch.setattr("app.main.check_redis_connection", mock_true)
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["services"]["postgres"]["status"] == "online"
    assert data["services"]["postgres"]["latency_ms"] == 5.23
    assert data["services"]["mongodb"]["status"] == "online"
    assert data["services"]["redis"]["status"] == "online"

@pytest.mark.asyncio
async def test_health_endpoint_unhealthy(monkeypatch):
    """Test health endpoint returning unhealthy (503) if any database is offline."""
    async def mock_postgres_offline():
        return False, 0.0
    async def mock_healthy():
        return True, 1.2
    
    # Mock PostgreSQL to be offline, others online
    monkeypatch.setattr("app.main.check_postgres_connection", mock_postgres_offline)
    monkeypatch.setattr("app.main.check_mongodb_connection", mock_healthy)
    monkeypatch.setattr("app.main.check_redis_connection", mock_healthy)
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
    
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "unhealthy"
    assert data["services"]["postgres"]["status"] == "offline"
    assert data["services"]["postgres"]["latency_ms"] is None
    assert data["services"]["mongodb"]["status"] == "online"
    assert data["services"]["redis"]["status"] == "online"
