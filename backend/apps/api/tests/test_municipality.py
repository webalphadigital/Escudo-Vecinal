import pytest
from fastapi import HTTPException

from app.core import config
from app.routers.certificate import _short_name, issue
from app.routers.municipality import _visible
from app.schemas.schemas import CertIn


def test_municipality_hides_groups_below_k_min():
    result = _visible({
        "simulations": 4, "correct": 3, "verifications": 5,
        "categories": [{"name": "A", "count": 4}, {"name": "B", "count": 5}],
        "modules": [{"id": "m1", "title": "Módulo 1", "completed": 4},
                    {"id": "m2", "title": "Módulo 2", "completed": 6}],
    }, 5)
    assert "simulations" not in result
    assert "detection_rate" not in result
    assert result["verifications"] == 5
    assert result["scam_types"] == [{"name": "B", "value": 100}]
    assert result["modules"] == [{"id": "m2", "title": "Módulo 2", "completed": 6}]


def test_municipality_omits_empty_aggregate_fields():
    result = _visible({"simulations": 0, "correct": 0, "verifications": 0,
                       "categories": [], "modules": []}, 5)
    assert result == {}


def test_certificate_public_name_is_abbreviated():
    assert _short_name("María Fernanda Pérez") == "María P."
    assert _short_name("Carlos") == "Carlos"
    assert _short_name("") == ""


def test_production_refuses_default_certificate_salt(monkeypatch):
    monkeypatch.setattr(config, "ENV", "production")
    monkeypatch.setattr(config, "CERT_SALT", "dev-salt")
    with pytest.raises(HTTPException) as exc:
        issue(CertIn(name="Persona de prueba"), {"id": "user-test", "verified": True})
    assert exc.value.status_code == 503


def test_authorized_municipality_uses_active_database_grant_not_user_metadata(monkeypatch):
    from app.routers import municipality

    calls = []

    class Query:
        def select(self, value):
            calls.append(("select", value))
            return self

        def eq(self, key, value):
            calls.append(("eq", key, value))
            return self

        def limit(self, value):
            calls.append(("limit", value))
            return self

        def execute(self):
            class Result:
                data = [{"municipality": "San Salvador de Jujuy", "role": "viewer"}]
            return Result()

    class Client:
        def table(self, name):
            calls.append(("table", name))
            return Query()

    monkeypatch.setattr(municipality, "db", lambda: Client())
    user = {
        "id": "auth-user-123",
        "verified": True,
        "municipality": "Municipio falsificado desde metadata",
    }

    assert municipality._authorized_municipality(user) == "San Salvador de Jujuy"
    assert ("eq", "user_id", "auth-user-123") in calls
    assert ("eq", "active", True) in calls
    assert ("table", "municipality_admins") in calls


def test_authorized_municipality_fails_closed_without_active_grant(monkeypatch):
    from app.routers import municipality

    class Query:
        def select(self, value):
            return self

        def eq(self, key, value):
            return self

        def limit(self, value):
            return self

        def execute(self):
            class Result:
                data = []
            return Result()

    class Client:
        def table(self, name):
            return Query()

    monkeypatch.setattr(municipality, "db", lambda: Client())
    with pytest.raises(HTTPException) as exc:
        municipality._authorized_municipality({
            "id": "unassigned-user",
            "verified": True,
            "municipality": "Municipio declarado por el usuario",
        })
    assert exc.value.status_code == 403


def test_metrics_rpc_receives_only_database_authorized_municipality(monkeypatch):
    from app.routers import municipality

    captured = {}

    class Rpc:
        def execute(self):
            class Result:
                data = {"simulations": 0, "correct": 0, "verifications": 0,
                        "categories": [], "modules": []}
            return Result()

    class Client:
        def rpc(self, name, params):
            captured["name"] = name
            captured["params"] = params
            return Rpc()

    monkeypatch.setattr(municipality, "db", lambda: Client())
    municipality._metrics_data("San Salvador de Jujuy", None, None)
    assert captured["name"] == "municipality_metrics"
    assert captured["params"]["p_municipality"] == "San Salvador de Jujuy"
    assert captured["params"]["p_from"] is None
    assert captured["params"]["p_to"] is None
