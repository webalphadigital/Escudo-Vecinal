import os
from types import SimpleNamespace

from fastapi import Request

from app.core.ratelimit import _client_ip
from app.services import ai
from app.services.analyzer import analyze


def make_request(xff, peer="10.0.0.9"):
    headers = [(b"x-forwarded-for", xff.encode())] if xff is not None else []
    scope = {"type": "http", "headers": headers, "client": (peer, 1234), "method": "GET", "path": "/"}
    return Request(scope)


def test_forwarded_for_uses_trusted_hop_not_leftmost(monkeypatch):
    monkeypatch.setenv("TRUSTED_PROXY_HOPS", "1")
    assert _client_ip(make_request("198.51.100.99, 203.0.113.8")) == "203.0.113.8"


def test_forwarded_for_multiple_trusted_hops(monkeypatch):
    monkeypatch.setenv("TRUSTED_PROXY_HOPS", "2")
    assert _client_ip(make_request("198.51.100.99, 203.0.113.8, 203.0.113.9")) == "203.0.113.8"


def test_forwarded_for_forged_header_falls_back_if_chain_short(monkeypatch):
    monkeypatch.setenv("TRUSTED_PROXY_HOPS", "2")
    assert _client_ip(make_request("1.2.3.4")) == "10.0.0.9"


def test_ai_refine_does_not_send_original_message(monkeypatch):
    captured = {}

    class Response:
        def raise_for_status(self):
            pass
        def json(self):
            return {"content": [{"text": '{"risk":"bajo","title":"ok","signals":[],"advice":"ok"}'}]}

    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return Response()

    monkeypatch.setattr(ai.config, "AI_API_KEY", "test-key")
    monkeypatch.setattr(ai.httpx, "post", fake_post)
    base = analyze("Mi DNI es 12345678 y mi clave es secreta")
    ai.refine("whatsapp", base)
    sent = str(captured.get("json", {}))
    assert "12345678" not in sent
    assert "secreta" not in sent
    assert "Mi DNI" not in sent


def test_ai_refine_payload_only_generic_features(monkeypatch):
    captured = {}
    class Response:
        def raise_for_status(self):
            pass
        def json(self):
            return {"content": [{"text": '{"risk":"medio","title":"revisar","signals":[],"advice":"verificar"}'}]}
    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return Response()
    monkeypatch.setattr(ai.config, "AI_API_KEY", "test-key")
    monkeypatch.setattr(ai.httpx, "post", fake_post)
    ai.refine("email", analyze("Oferta laboral: enviar CV"))
    payload = str(captured.get("json", {}))
    assert "text original" not in payload
    assert "Oferta laboral:" not in payload



from app.core.config import _validated_k_min


def test_k_min_defaults_and_accepts_safe_values():
    assert _validated_k_min("5") == 5
    assert _validated_k_min("12") == 12


def test_k_min_rejects_values_below_privacy_floor():
    import pytest
    with pytest.raises(ValueError, match="greater than or equal to 5"):
        _validated_k_min("4")


def test_k_min_rejects_invalid_configuration():
    import pytest
    with pytest.raises(ValueError, match="integer"):
        _validated_k_min("not-a-number")
