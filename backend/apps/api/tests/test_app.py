from fastapi.testclient import TestClient

from app.main import app

# CORS must allow only the explicitly configured production origin.

client = TestClient(app)


def test_health_endpoint_returns_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_expected_api_routers_are_registered():
    paths = set(app.openapi()["paths"].keys())
    assert "/api/analyze" in paths
    assert "/api/auth/login" in paths
    assert "/api/modules" in paths
    assert "/api/simulations" in paths
    assert "/api/certificate" in paths
    assert "/api/certificate/verify/{code}" in paths
    assert "/api/municipality/metrics" in paths
    assert "/api/campaigns/resolve" not in paths


def test_cors_allows_only_configured_production_origin():
    response = client.options("/api/health", headers={
        "Origin": "https://escudo-vecinal-pi.vercel.app",
        "Access-Control-Request-Method": "GET",
    })
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://escudo-vecinal-pi.vercel.app"


def test_cors_rejects_unconfigured_vercel_preview_origin():
    response = client.options("/api/health", headers={
        "Origin": "https://escudo-vecinal-git-monorepo-escudo-vecinal-preview.vercel.app",
        "Access-Control-Request-Method": "GET",
    })
    assert "access-control-allow-origin" not in response.headers


def test_cors_rejects_untrusted_origin():
    response = client.options("/api/health", headers={
        "Origin": "https://example-attacker.com",
        "Access-Control-Request-Method": "GET",
    })
    assert "access-control-allow-origin" not in response.headers
