import os
from dotenv import load_dotenv

load_dotenv()


def _list(v: str):
    return [x.strip() for x in v.split(",") if x.strip()]


SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY", "")
SUPABASE_SERVICE_ROLE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")

FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://escudo-vecinal-pi.vercel.app").rstrip("/")
CORS_ORIGINS = _list(os.environ.get("CORS_ORIGINS", f"{FRONTEND_URL},http://127.0.0.1:3000,http://localhost:3000"))
# Permite previews del proyecto Escudo Vecinal en Vercel sin abrir CORS a cualquier origen.
CORS_ORIGIN_REGEX = os.environ.get(
    "CORS_ORIGIN_REGEX",
    r"https://escudo-vecinal(?:-[a-z0-9-]+)?\\.vercel\\.app",
)

RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
RESEND_FROM = os.environ.get("RESEND_FROM", "Escudo Vecinal <onboarding@resend.dev>")

AI_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
AI_MODEL = os.environ.get("AI_MODEL", "claude-sonnet-5-5")

MONAD_RPC_URL = os.environ.get("MONAD_RPC_URL", "")
CERT_CONTRACT_ADDRESS = os.environ.get("CERT_CONTRACT_ADDRESS", "")
ISSUER_PRIVATE_KEY = os.environ.get("ISSUER_PRIVATE_KEY", "")
CERT_SALT = os.environ.get("CERT_SALT", "dev-salt")
EXPLORER_TX_URL = os.environ.get("EXPLORER_TX_URL", "")

K_MIN = int(os.environ.get("K_MIN", "5"))

