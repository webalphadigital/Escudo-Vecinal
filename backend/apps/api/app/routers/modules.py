from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from ..core.deps import db, get_optional_user, require_verified

router = APIRouter(prefix="/api/modules", tags=["modules"])


def _done(user: Optional[dict]) -> set:
    if not user:
        return set()
    rows = db().table("module_progress").select("module_id").eq("user_id", user["id"]).execute().data
    return {r["module_id"] for r in rows}


def _out(m: dict, done: set) -> dict:
    return {
        "id": m["id"], "title": m["title"], "icon": m["icon"], "sponsor": m["sponsor"],
        "tips": m["tips"], "ref": m["ref"], "completed": m["id"] in done,
    }


@router.get("")
def list_modules(user: Optional[dict] = Depends(get_optional_user)):
    rows = db().table("modules").select("*").order("position").execute().data
    done = _done(user)
    return [_out(m, done) for m in rows]


@router.get("/{module_id}")
def get_module(module_id: str, user: Optional[dict] = Depends(get_optional_user)):
    rows = db().table("modules").select("*").eq("id", module_id).limit(1).execute().data
    if not rows:
        raise HTTPException(404, "Módulo no encontrado")
    return _out(rows[0], _done(user))


@router.post("/{module_id}/complete")
def complete_module(module_id: str, user: dict = Depends(require_verified)):
    rows = db().table("modules").select("id").eq("id", module_id).limit(1).execute().data
    if not rows:
        raise HTTPException(404, "Módulo no encontrado")
    db().table("module_progress").upsert(
        {"user_id": user["id"], "module_id": module_id}, on_conflict="user_id,module_id"
    ).execute()
    return {"ok": True, "completed": True}
