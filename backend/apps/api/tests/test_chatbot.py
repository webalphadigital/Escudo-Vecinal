from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import chatbot as chatbot_router
from app.services import chatbot


def test_verified_guidance_does_not_call_ai(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: (_ for _ in ()).throw(AssertionError("AI should not be called")))
    result = chatbot.reply("Me piden el código OTP por WhatsApp", "citizen")
    assert result["mode"] == "verified"
    assert "No compartas" in result["answer"]


def test_institutional_guidance_is_curated(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: (_ for _ in ()).throw(AssertionError("AI should not be called")))
    result = chatbot.reply("¿Qué puede hacer una institución para prevenir estafas?", "institutional")
    assert result["mode"] == "verified"
    assert "K_MIN" in result["answer"]


def test_unknown_question_uses_ai_fallback(monkeypatch):
    seen = {}
    def fake_ai(message, scope):
        seen["message"] = message
        seen["scope"] = scope
        return "Respuesta generada"
    monkeypatch.setattr(chatbot, "_ask_ai", fake_ai)
    result = chatbot.reply("¿Cómo explico la ingeniería social en una charla?", "institutional")
    assert result == {"answer": "Respuesta generada", "mode": "ai"}
    assert seen == {"message": "¿Cómo explico la ingeniería social en una charla?", "scope": "institutional"}


def test_personal_data_is_not_forwarded_to_ai(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: (_ for _ in ()).throw(AssertionError("Sensitive input must not reach AI")))
    result = chatbot.reply("Mi correo es fabian@example.com, ¿qué hago?", "citizen")
    assert result["mode"] == "protected"
    assert "no voy a procesar" in result["answer"]


def test_general_alias_question_is_not_blocked(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: "Orientación general")
    result = chatbot.reply("¿Qué es un alias bancario?", "citizen")
    assert result["mode"] == "ai"


def test_chatbot_http_endpoint(monkeypatch):
    monkeypatch.setattr(chatbot_router, "reply", lambda message, scope: {"answer": "Respuesta de prueba", "mode": "verified"})
    api = FastAPI()
    api.include_router(chatbot_router.router)
    response = TestClient(api).post(
        "/api/chatbot/message",
        json={"message": "¿Cómo puedo prevenir una estafa?", "scope": "citizen"},
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "Respuesta de prueba"
    assert "no guardamos" in response.json()["notice"].lower()


def test_chatbot_http_endpoint_rejects_oversized_message():
    api = FastAPI()
    api.include_router(chatbot_router.router)
    response = TestClient(api).post(
        "/api/chatbot/message",
        json={"message": "x" * 1201, "scope": "citizen"},
    )
    assert response.status_code == 422
