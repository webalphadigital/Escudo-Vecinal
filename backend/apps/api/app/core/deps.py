from typing import Optional

from fastapi import Depends, Header, HTTPException
from supabase import Client, create_client

from . import config

_service: Optional[Client] = None
_verifier: Optional[Client] = None


def db() -> Client:
    """Cliente con service role: solo para el backend, nunca se expone."""
    global _service
    if _service is None:
        _service = create_client(config.SUPABASE_URL, config.SUPABASE_SERVICE_ROLE_KEY)
    return _service


def auth_client() -> Client:
    """Cliente NUEVO por llamada para login/registro, así no se mezcla la sesión
    de un usuario con el cliente service role."""
    return create_client(config.SUPABASE_URL, config.SUPABASE_ANON_KEY)


def _verify_client() -> Client:
    global _verifier
    if _verifier is None:
        _verifier = create_client(config.SUPABASE_URL, config.SUPABASE_ANON_KEY)
    return _verifier


def user_from_token(token: str) -> dict:
    u = _verify_client().auth.get_user(token).user
    meta = u.user_metadata or {}
    return {
        "id": u.id,
        "email": u.email,
        "verified": u.email_confirmed_at is not None,
        "name": meta.get("name", ""),
        "municipality": meta.get("municipality", ""),
    }


def get_optional_user(authorization: Optional[str] = Header(default=None)) -> Optional[dict]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    try:
        return user_from_token(authorization[7:].strip())
    except Exception:
        return None


def get_current_user(user: Optional[dict] = Depends(get_optional_user)) -> dict:
    if not user:
        raise HTTPException(401, "Sesión inválida o vencida")
    return user


def require_verified(user: dict = Depends(get_current_user)) -> dict:
    if not user["verified"]:
        raise HTTPException(403, "Verificá tu email para continuar")
    return user


def verified_municipality_for_user(user: Optional[dict]) -> Optional[str]:
    """Return a municipality only when Alpha Digital has explicitly verified membership."""
    if not user:
        return None
    try:
        rows = (
            db().table("municipality_memberships")
            .select("municipality")
            .eq("user_id", user["id"])
            .eq("active", True)
            .limit(1)
            .execute()
            .data
        )
        if not rows:
            return None
        value = (rows[0].get("municipality") or "").strip()
        return value or None
    except Exception:
        # Fail closed: never fall back to user-editable auth metadata.
        return None
