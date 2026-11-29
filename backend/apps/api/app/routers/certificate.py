import hashlib
import secrets
import string

from fastapi import APIRouter, Depends, HTTPException

from ..core import config
from ..core.deps import db, get_current_user, require_verified
from ..schemas.schemas import CertIn
from ..services.chain import register_hash

router = APIRouter(prefix="/api/certificate", tags=["certificate"])


def _modules_total() -> int:
    return len(db().table("modules").select("id").execute().data)


def _modules_done(uid: str) -> int:
    return len(db().table("module_progress").select("module_id").eq("user_id", uid).execute().data)


def _cert(uid: str):
    rows = db().table("certificates").select("*").eq("user_id", uid).limit(1).execute().data
    return rows[0] if rows else None


def _out(c: dict) -> dict:
    tx = c.get("tx_hash")
    return {
        "issued": True, "eligible": False, "name": c["name"], "code": c["code"], "tx_hash": tx,
        "explorer_url": f"{config.EXPLORER_TX_URL}{tx}" if tx and config.EXPLORER_TX_URL else None,
    }


@router.get("")
def status(user: dict = Depends(get_current_user)):
    c = _cert(user["id"])
    if c:
        return _out(c)
    total = _modules_total()
    return {"issued": False, "eligible": bool(user["verified"] and total and _modules_done(user["id"]) >= total)}


@router.post("")
def issue(body: CertIn, user: dict = Depends(require_verified)):
    if _cert(user["id"]):
        raise HTTPException(409, "Ya emitiste tu certificado.")
    total = _modules_total()
    if not total or _modules_done(user["id"]) < total:
        raise HTTPException(403, f"Completá los {total} módulos para obtener el certificado.")
    code = "EV-" + "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))
    cert_hash = hashlib.sha256(f"{code}:{config.CERT_SALT}".encode()).hexdigest()
    tx = register_hash(cert_hash)  # solo el hash va a la blockchain; si falla queda en null y se reintenta
    try:
        res = db().table("certificates").insert({
            "user_id": user["id"], "name": body.name.strip(), "code": code, "cert_hash": cert_hash, "tx_hash": tx,
        }).execute()
    except Exception:
        raise HTTPException(409, "Ya emitiste tu certificado.")
    return {"ok": True, **_out(res.data[0])}
