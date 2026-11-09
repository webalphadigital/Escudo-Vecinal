import httpx

from ..core import config


def send_welcome(email: str, name: str) -> None:
    """Email de bienvenida por Resend (best-effort). La verificación la envía Supabase Auth
    configurado con el SMTP de Resend (ver README)."""
    if not config.RESEND_API_KEY:
        return
    safe = name.replace("<", "").replace(">", "")
    try:
        httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {config.RESEND_API_KEY}"},
            json={
                "from": config.RESEND_FROM,
                "to": [email],
                "subject": "Bienvenida/o a Escudo Vecinal",
                "html": f"<p>Hola {safe}, gracias por sumarte a Escudo Vecinal.</p>"
                        "<p>Confirmá tu cuenta con el email de verificación que te enviamos y empezá a aprender a reconocer estafas.</p>",
            },
            timeout=6.0,
        )
    except Exception:
        pass
