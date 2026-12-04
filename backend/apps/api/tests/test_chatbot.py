import pytest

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


def test_general_alias_question_gets_curated_educational_answer(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: (_ for _ in ()).throw(AssertionError("Educational alias question must not call AI")))
    result = chatbot.reply("¿Qué es un alias bancario?", "citizen")
    assert result["mode"] == "verified"
    assert "identificador corto" in result["answer"]
    assert "No es una contraseña" in result["answer"]


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Me llegó un WhatsApp que dice que gané un premio", "premio"),
        ("Me ofrecen trabajo y me piden pagar para entrar", "inscripción"),
        ("Me llegó un aviso de paquete retenido con un enlace para pagar", "paquete"),
        ("Ya transferí plata a una persona que me estafó", "transferiste"),
        ("Me llegó un código que no pedí", "No compartas"),
        ("¿Cómo puedo saber si el enlace del banco es verdadero?", "No abras enlaces"),
        ("¿Cómo uso la app?", "Para empezar en Escudo Vecinal"),
        ("¿Cómo entro a los módulos?", "Módulos de 5 minutos"),
        ("Quiero practicar con mensajes simulados", "Practica con mensajes simulados"),
        ("¿Cómo funciona el verificador?", "Verificador de mensajes"),
        ("¿Necesito registrarme para guardar mi progreso?", "La cuenta es opcional"),
    ],
)
def test_common_natural_questions_receive_curated_guidance(monkeypatch, message, expected):
    monkeypatch.setattr(
        chatbot,
        "_ask_ai",
        lambda message, scope: (_ for _ in ()).throw(AssertionError("Known intents must not call AI")),
    )
    result = chatbot.reply(message, "citizen")
    assert result["mode"] == "verified"
    assert expected.lower() in result["answer"].lower()


def test_fallback_invites_natural_language_without_forcing_categories(monkeypatch):
    monkeypatch.setattr(chatbot, "_ask_ai", lambda message, scope: None)
    result = chatbot.reply("Tengo una duda que no está contemplada", "citizen")
    assert result["mode"] == "fallback"
    assert "con tus propias palabras" in result["answer"]
    assert "Reformulá tu consulta con alguno de esos temas" not in result["answer"]
