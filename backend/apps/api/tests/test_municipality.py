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

def test_certificate_refuses_missing_or_short_salt(monkeypatch):
    monkeypatch.setattr(config, "ENV", "development")
    monkeypatch.setattr(config, "CERT_SALT", "short")
    with pytest.raises(HTTPException) as exc:
        issue(CertIn(name="Persona de prueba"), {"id": "user-test", "verified": True})
    assert exc.value.status_code == 503

from datetime import datetime, timezone
from app.routers.municipality import _window

# Protect institutional aggregates against date-range differencing.


def test_metrics_accept_only_one_complete_utc_calendar_week():
    start = datetime(2026, 11, 23, tzinfo=timezone.utc)
    end = datetime(2026, 11, 30, tzinfo=timezone.utc)
    assert _window(start, end) == (start, end)


@pytest.mark.parametrize("start,end", [
    (datetime(2026, 11, 24, tzinfo=timezone.utc), datetime(2026, 12, 1, tzinfo=timezone.utc)),
    (datetime(2026, 11, 23, tzinfo=timezone.utc), datetime(2026, 12, 7, tzinfo=timezone.utc)),
    (datetime(2026, 11, 23, 1, tzinfo=timezone.utc), datetime(2026, 11, 30, 1, tzinfo=timezone.utc)),
])
def test_metrics_reject_arbitrary_or_overlapping_windows(start, end):
    with pytest.raises(HTTPException) as exc:
        _window(start, end)
    assert exc.value.status_code == 422


def test_metrics_rejects_one_sided_date_range():
    with pytest.raises(HTTPException) as exc:
        _window(datetime(2026, 11, 23, tzinfo=timezone.utc), None)
    assert exc.value.status_code == 422

def test_metrics_rejects_unbounded_all_time_query():
    with pytest.raises(HTTPException) as exc:
        _window(None, None)
    assert exc.value.status_code == 422
