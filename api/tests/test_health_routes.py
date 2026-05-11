def test_root_endpoint(client):
    """Root endpoint returns health OK."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["health"] == "OK"
    assert data["name"] == "souffle-api"


def test_health_check(client):
    """Health endpoint returns structured response."""
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["status"] == "healthy"


def test_readiness_check(client):
    """Readiness endpoint returns ready status."""
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["ready"] is True
