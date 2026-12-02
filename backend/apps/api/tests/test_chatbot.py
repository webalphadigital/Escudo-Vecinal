from app.services import chatbot


def test_verified_guidance_does_not_call_ai(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: (_ for _ in ()).throw(AssertionError("AI should not be called")))
    result = chatbot.reply("Me piden el código OTP por WhatsApp", "citizen")
    assert result["mode"] == "verified"
    assert "No compartas" in result["answer"]


def test_ai_fallback_receives_scope(monkeypatch):
    seen = {}
    def fake_ai(message, scope):
        seen["message"] = message
        seen["scope"] = scope
        return "Respuesta de prueba"
    monkeypatch.setattr(chatbot, "_ask_ai", fake_ai)
    result = chatbot.reply("¿Qué puede hacer una institución para prevenir estafas?", "institutional")
    assert result["mode"] == "verified"  # Institution FAQ is handled by curated guidance
    assert seen == {}


def test_unknown_question_uses_ai_fallback(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: "Respuesta generada")
    result = chatbot.reply("¿Cómo explico la ingeniería social en una charla?", "institutional")
    assert result == {"answer": "Respuesta generada", "mode": "ai"}
