from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_expected_api_routers_are_registered():
    paths = {route.path for route in app.routes}

    assert "/api/analyze" in paths
    assert "/api/auth/login" in paths
    assert "/api/modules" in paths
    assert "/api/simulations" in paths
    assert "/api/certificate" in paths
    assert "/api/municipality/metrics" in paths
