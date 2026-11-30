from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException

from ..core import config
from ..core.deps import auth_client, db, get_current_user, user_from_token
from ..core.ratelimit import limiter
from ..schemas.schemas import EmailIn, LoginIn, RegisterIn, ResetIn
from ..services.emailer import send_welcome

router = APIRouter(prefix="/api/auth", tags=["auth"])
REGISTER_RESPONSE = {
    "ok": True,
    "message": "Si los datos permiten crear una cuenta, recibirás un email para continuar.",
}


def _err(e: Exception) -> str:
    m = str(e).lower()
    if "password" in m:
        return "La contraseña no es válida o es demasiado débil."
    return "No se pudo completar la operación."


@router.post("/register", dependencies=[Depends(limiter(5, 60))])
def register(body: RegisterIn):
    try:
        res = auth_client().auth.sign_up({
            "email": body.email,
            "password": body.password,
            "options": {
                "data": {"name": body.name, "municipality": body.municipality},
                "email_redirect_to": f"{config.FRONTEND_URL}/?verified=1",
            },
        })
        if res.user and getattr(res.user, "identities", None):
            if len(res.user.identities) > 0:
                send_welcome(body.email, body.name)
    except Exception as exc:
        # Existing-account and provider errors intentionally share the same public response.
        if "password" in str(exc).lower():
            raise HTTPException(400, "La contraseña no es válida o es demasiado débil.")
    return REGISTER_RESPONSE


@router.post("/login", dependencies=[Depends(limiter(10, 60))])
def login(body: LoginIn):
    try:
        res = auth_client().auth.sign_in_with_password({"email": body.email, "password": body.password})
    except Exception as e:
        if "confirm" in str(e).lower():
            raise HTTPException(403, "Tu cuenta todavía no está verificada. Revisá tu email.")
        raise HTTPException(401, "Email o contraseña incorrectos.")
    u, s = res.user, res.session
    meta = u.user_metadata or {}
    return {
        "token": s.access_token,
        "user": {
            "id": u.id, "name": meta.get("name", ""), "email": u.email,
            "municipality": meta.get("municipality", ""), "verified": u.email_confirmed_at is not None,
        },
    }


@router.post("/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    if authorization and authorization.lower().startswith("bearer "):
        try:
            db().auth.admin.sign_out(authorization[7:].strip())
        except Exception:
            pass
    return {"ok": True}


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {"user": user}


@router.post("/resend-verification", dependencies=[Depends(limiter(3, 60))])
def resend_verification(body: EmailIn):
    try:
        auth_client().auth.resend({
            "type": "signup",
            "email": body.email,
            "options": {"email_redirect_to": f"{config.FRONTEND_URL}/?verified=1"},
        })
    except Exception:
        pass
    return {"ok": True, "message": "Si la cuenta existe y no está verificada, te reenviamos el email."}


@router.post("/forgot-password", dependencies=[Depends(limiter(3, 60))])
def forgot_password(body: EmailIn):
    try:
        auth_client().auth.reset_password_for_email(body.email, {"redirect_to": f"{config.FRONTEND_URL}/?reset=1"})
    except Exception:
        pass
    return {"ok": True, "message": "Si la cuenta existe, te enviamos un email para restablecer la contraseña."}


@router.post("/reset-password", dependencies=[Depends(limiter(5, 60))])
def reset_password(body: ResetIn):
    try:
        user = user_from_token(body.token)
        db().auth.admin.update_user_by_id(user["id"], {"password": body.password})
    except Exception:
        raise HTTPException(400, "El link venció o no es válido.")
    return {"ok": True, "message": "Contraseña actualizada. Ya podés iniciar sesión."}
