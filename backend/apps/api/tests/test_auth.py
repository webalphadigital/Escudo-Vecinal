from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.main import app
from app.routers import auth

client = TestClient(app)


def payload():
    return {
        "name": "Vecino de prueba",
        "email": "vecino@example.com",
        "password": "ClaveSegura123",
        "municipality": "San Salvador de Jujuy",
    }


def test_register_returns_service_unavailable_when_supabase_fails(monkeypatch):
    class Auth:
        def sign_up(self, data):
            raise RuntimeError("connection refused")

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/register", json=payload())
    assert response.status_code == 503
    assert "servicio de cuentas" in response.json()["message"]


def test_register_success_keeps_generic_confirmation_message(monkeypatch):
    class Auth:
        def sign_up(self, data):
            assert data["email"] == "vecino@example.com"
            assert data["options"]["data"]["municipality"] == "San Salvador de Jujuy"
            return SimpleNamespace(user=SimpleNamespace(identities=[object()]))

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    monkeypatch.setattr(auth, "send_welcome", lambda email, name: None)
    response = client.post("/api/auth/register", json=payload())
    assert response.status_code == 200
    assert response.json()["ok"] is True
    assert "email" in response.json()["message"]


def test_login_distinguishes_invalid_credentials(monkeypatch):
    class Auth:
        def sign_in_with_password(self, data):
            raise RuntimeError("Invalid login credentials")

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/login", json={
        "email": "vecino@example.com",
        "password": "ClaveIncorrecta",
    })
    assert response.status_code == 401
    assert response.json()["message"] == "Email o contraseña incorrectos."


def test_login_reports_provider_failure_as_service_unavailable(monkeypatch):
    class Auth:
        def sign_in_with_password(self, data):
            raise RuntimeError("connection timeout")

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/login", json={
        "email": "vecino@example.com",
        "password": "ClaveSegura123",
    })
    assert response.status_code == 503


def test_login_returns_session_for_verified_user(monkeypatch):
    user = SimpleNamespace(
        id="user-123",
        email="vecino@example.com",
        email_confirmed_at="2026-11-30T12:00:00Z",
        user_metadata={"name": "Vecino", "municipality": "San Salvador de Jujuy"},
    )
    session = SimpleNamespace(access_token="test-access-token")

    class Auth:
        def sign_in_with_password(self, data):
            return SimpleNamespace(user=user, session=session)

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/login", json={
        "email": "vecino@example.com",
        "password": "ClaveSegura123",
    })
    assert response.status_code == 200
    assert response.json()["token"] == "test-access-token"
    assert response.json()["user"]["verified"] is True
    assert response.json()["user"]["municipality"] == "San Salvador de Jujuy"


def test_login_rejects_unverified_user(monkeypatch):
    user = SimpleNamespace(
        id="user-456",
        email="vecino@example.com",
        email_confirmed_at=None,
        user_metadata={},
    )

    class Auth:
        def sign_in_with_password(self, data):
            return SimpleNamespace(user=user, session=None)

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/login", json={
        "email": "vecino@example.com",
        "password": "ClaveSegura123",
    })
    assert response.status_code == 403
    assert "verificada" in response.json()["message"]


def test_login_returns_refresh_token(monkeypatch):
    user = SimpleNamespace(
        id="user-789",
        email="municipio@example.com",
        email_confirmed_at="2026-12-01T12:00:00Z",
        user_metadata={"name": "Administración", "municipality": "Jujuy"},
    )
    session = SimpleNamespace(
        access_token="access-1",
        refresh_token="refresh-1",
        expires_at=1790000000,
        expires_in=3600,
    )

    class Auth:
        def sign_in_with_password(self, data):
            return SimpleNamespace(user=user, session=session)

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/login", json={
        "email": "municipio@example.com",
        "password": "ClaveSegura123",
    })

    assert response.status_code == 200
    assert response.json()["token"] == "access-1"
    assert response.json()["refresh_token"] == "refresh-1"
    assert response.json()["expires_in"] == 3600


def test_refresh_rotates_and_returns_both_tokens(monkeypatch):
    user = SimpleNamespace(
        id="user-123",
        email="municipio@example.com",
        email_confirmed_at="2026-12-01T12:00:00Z",
        user_metadata={"name": "Administración", "municipality": "Jujuy"},
    )
    session = SimpleNamespace(
        access_token="new-access-token",
        refresh_token="new-refresh-token",
        expires_at=1790000000,
        expires_in=3600,
    )

    class Auth:
        def refresh_session(self, refresh_token):
            assert refresh_token == "old-refresh-token-123456"
            return SimpleNamespace(user=user, session=session)

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/refresh", json={"refresh_token": "old-refresh-token-123456"})

    assert response.status_code == 200
    assert response.json()["token"] == "new-access-token"
    assert response.json()["refresh_token"] == "new-refresh-token"
    assert response.json()["user"]["verified"] is True


def test_refresh_rejects_invalid_refresh_token_without_leaking_provider_error(monkeypatch):
    class Auth:
        def refresh_session(self, refresh_token):
            raise RuntimeError("sensitive provider response")

    monkeypatch.setattr(auth, "auth_client", lambda: SimpleNamespace(auth=Auth()))
    response = client.post("/api/auth/refresh", json={"refresh_token": "x" * 30})

    assert response.status_code == 401
    assert response.json()["message"] == "La sesión venció. Iniciá sesión nuevamente."
    assert "sensitive" not in response.text
