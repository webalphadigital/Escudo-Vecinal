import logging
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException

from ..core import config
from ..core.deps import auth_client, db, get_current_user
from ..core.ratelimit import limiter
from ..schemas.schemas import EmailIn, LoginIn, RefreshIn, RegisterIn, RecoveryOtpIn
from ..services.emailer import send_welcome

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["auth"])
REGISTER_RESPONSE = {
    "ok": True,
    "message": "Si los datos permiten crear una cuenta, recibirás un email para continuar.",
}


def _auth_error_kind(exc: Exception) -> str:
    """Classify provider errors without returning internal details to the browser."""
    message = str(exc).lower()
    if "confirm" in message or "not confirmed" in message:
        return "unverified"
    if any(term in message for term in (
        "invalid login credentials", "invalid credentials", "invalid email or password",
        "user not found", "password is incorrect", "invalid password",
    )):
        return "credentials"
    if "password" in message and any(term in message for term in ("weak", "short", "at least", "invalid")):
        return "password"
    return "provider"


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
    except Exception as exc:
        kind = _auth_error_kind(exc)
        if kind == "password":
            raise HTTPException(400, "La contraseña no es válida o es demasiado débil.")
        if kind == "credentials":
            # Do not reveal whether an email is already registered.
            return REGISTER_RESPONSE
        logger.error("Supabase signup failed (%s)", type(exc).__name__)
        raise HTTPException(
            503,
            "No pudimos conectar con el servicio de cuentas. Intentá nuevamente más tarde.",
        )

    # Supabase may return an empty identities list for an existing account.
    # Keep the response generic to avoid account enumeration.
    if res.user and getattr(res.user, "identities", None):
        if len(res.user.identities) > 0:
            try:
                send_welcome(body.email, body.name)
            except Exception as exc:
                logger.warning("Welcome email could not be sent (%s)", type(exc).__name__)
    return REGISTER_RESPONSE


@router.post("/login", dependencies=[Depends(limiter(10, 60))])
def login(body: LoginIn):
    try:
        res = auth_client().auth.sign_in_with_password({
            "email": body.email,
            "password": body.password,
        })
    except Exception as exc:
        kind = _auth_error_kind(exc)
        if kind == "unverified":
            raise HTTPException(403, "Tu cuenta todavía no está verificada. Revisá tu email.")
        if kind in ("credentials", "password"):
            raise HTTPException(401, "Email o contraseña incorrectos.")
        logger.error("Supabase login failed (%s)", type(exc).__name__)
        raise HTTPException(
            503,
            "No pudimos conectar con el servicio de cuentas. Intentá nuevamente más tarde.",
        )

    u, session = res.user, res.session
    if not u or not session or not session.access_token:
        if u and not u.email_confirmed_at:
            raise HTTPException(403, "Tu cuenta todavía no está verificada. Revisá tu email.")
        logger.error("Supabase login returned no user or session")
        raise HTTPException(503, "El servicio de cuentas no pudo iniciar la sesión. Intentá nuevamente.")
    meta = u.user_metadata or {}
    return {
        "token": session.access_token,
        "refresh_token": getattr(session, "refresh_token", None),
        "expires_at": getattr(session, "expires_at", None),
        "expires_in": getattr(session, "expires_in", None),
        "user": {
            "id": u.id,
            "name": meta.get("name", ""),
            "email": u.email,
            "municipality": meta.get("municipality", ""),
            "verified": u.email_confirmed_at is not None,
        },
    }



@router.post("/refresh", dependencies=[Depends(limiter(20, 60))])
def refresh_session(body: RefreshIn):
    """Exchange a Supabase refresh token and return the rotated session tokens."""
    try:
        result = auth_client().auth.refresh_session(body.refresh_token)
        session = result.session
        user = result.user
        if not session or not session.access_token or not session.refresh_token or not user:
            raise ValueError("Supabase refresh returned an incomplete session")
        meta = user.user_metadata or {}
        return {
            "token": session.access_token,
            "refresh_token": session.refresh_token,
            "expires_at": getattr(session, "expires_at", None),
            "expires_in": getattr(session, "expires_in", None),
            "user": {
                "id": user.id,
                "name": meta.get("name", ""),
                "email": user.email,
                "municipality": meta.get("municipality", ""),
                "verified": user.email_confirmed_at is not None,
            },
        }
    except Exception as exc:
        logger.warning("Supabase session refresh failed (%s)", type(exc).__name__)
        raise HTTPException(401, "La sesión venció. Iniciá sesión nuevamente.")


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
        auth_client().auth.reset_password_for_email(
            body.email,
            {"redirect_to": f"{config.FRONTEND_URL}/municipios.html?reset=1"},
        )
    except Exception as exc:
        # Keep the response generic; never disclose whether an account exists.
        logger.warning("Password recovery request failed (%s)", type(exc).__name__)
    return {
        "ok": True,
        "message": "Si la cuenta existe, recibirás un código de recuperación por correo.",
    }


@router.post("/verify-recovery-otp", dependencies=[Depends(limiter(5, 60))])
def verify_recovery_otp(body: RecoveryOtpIn):
    try:
        verified = auth_client().auth.verify_otp({
            "email": body.email,
            "token": body.token,
            "type": "recovery",
        })
        user = verified.user
        if not user or not user.id:
            raise ValueError("Recovery OTP did not return a user")
        db().auth.admin.update_user_by_id(user.id, {"password": body.password})
    except Exception as exc:
        logger.warning("Password recovery verification failed (%s)", type(exc).__name__)
        raise HTTPException(400, "El código no es válido o venció. Revisá el correo e intentá nuevamente.")
    return {"ok": True, "message": "Contraseña actualizada. Ya podés iniciar sesión."}
