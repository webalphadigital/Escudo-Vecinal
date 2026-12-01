from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..core import config
from ..core.deps import db, require_verified

router = APIRouter(prefix="/api/municipality", tags=["municipality"])

ACTION_BY_CATEGORY = {
    "Falso banco / token": "Campaña con bancos",
    "Familiar con número nuevo": "Taller para adultos mayores",
    "Premios falsos": "Campaña en redes",
    "Compras online": "Taller de compras seguras",
    "Enlaces sospechosos": "Campaña sobre enlaces falsos",
    "Pedido de dinero": "Charla de prevención",
}


def _authorized_municipality(user: dict) -> str:
    rows = (
        db().table("municipality_admins")
        .select("municipality,role")
        .eq("user_id", user["id"])
        .eq("active", True)
        .limit(1)
        .execute()
        .data
    )
    if not rows:
        raise HTTPException(403, "Tu cuenta no tiene una habilitación institucional activa.")
    municipality = (rows[0].get("municipality") or "").strip()
    if not municipality:
        raise HTTPException(403, "La habilitación institucional no tiene un municipio asignado.")
    return municipality


def _metrics_data(municipality: str, start: Optional[datetime], end: Optional[datetime]) -> dict:
    result = db().rpc("municipality_metrics", {
        "p_municipality": municipality,
        "p_from": start.isoformat() if start else None,
        "p_to": end.isoformat() if end else None,
    }).execute()
    return result.data or {}


def _audit(user: dict, municipality: str, endpoint: str) -> None:
    # Deliberately excludes IP, query values, payloads and personal data.
    try:
        db().table("access_audit").insert({
            "user_id": user["id"], "municipality": municipality, "endpoint": endpoint,
        }).execute()
    except Exception:
        # Audit failures are not silently represented as successful audit records.
        raise HTTPException(503, "No se pudo registrar la consulta institucional.")


def _window(from_value: Optional[datetime], to_value: Optional[datetime]):
    if (from_value is None) != (to_value is None):
        raise HTTPException(422, "Enviá from y to juntos, o ninguno para consultar todo el período.")
    if from_value is None:
        raise HTTPException(422, "Seleccioná una semana calendario completa para consultar los indicadores.")
    if from_value.tzinfo is None:
        from_value = from_value.replace(tzinfo=timezone.utc)
    if to_value.tzinfo is None:
        to_value = to_value.replace(tzinfo=timezone.utc)
    # Only one completed UTC calendar week can be queried. No all-time aggregate
    # is exposed, reducing the ability to infer suppressed small groups by subtraction.
    if from_value.utcoffset() != timedelta(0) or to_value.utcoffset() != timedelta(0):
        raise HTTPException(422, "El período debe estar expresado en UTC.")
    if from_value.weekday() != 0 or to_value.weekday() != 0:
        raise HTTPException(422, "Las consultas deben comenzar y terminar un lunes a las 00:00 UTC.")
    if from_value.time().isoformat() != "00:00:00" or to_value.time().isoformat() != "00:00:00":
        raise HTTPException(422, "Las consultas deben comenzar y terminar a las 00:00 UTC.")
    if to_value - from_value != timedelta(days=7):
        raise HTTPException(422, "Solo se permite consultar una semana calendario completa.")
    return from_value, to_value


def _visible(data: dict, k: int) -> dict:
    out = {}
    answers = int(data.get("simulations") or 0)
    correct = int(data.get("correct") or 0)
    events = int(data.get("verifications") or 0)
    if answers >= k:
        out["simulations"] = answers
        out["detection_rate"] = round(100 * correct / answers)
    if events >= k:
        out["verifications"] = events

    categories = [
        {"name": row.get("name"), "count": int(row.get("count") or 0)}
        for row in data.get("categories", [])
        if int(row.get("count") or 0) >= k
    ]
    visible_total = sum(row["count"] for row in categories)
    if visible_total:
        out["scam_types"] = [
            {"name": row["name"], "value": round(100 * row["count"] / visible_total)}
            for row in sorted(categories, key=lambda row: -row["count"])
        ]

    modules = [
        {"id": row.get("id"), "title": row.get("title"), "completed": int(row.get("completed") or 0)}
        for row in data.get("modules", [])
        if int(row.get("completed") or 0) >= k
    ]
    if modules:
        out["modules"] = modules
    return out


@router.get("/metrics")
def metrics(
    from_value: Optional[datetime] = Query(default=None, alias="from"),
    to_value: Optional[datetime] = Query(default=None, alias="to"),
    user: dict = Depends(require_verified),
):
    """Only exact database aggregates are returned; every group is K_MIN protected."""
    start, end = _window(from_value, to_value)
    municipality = _authorized_municipality(user)
    _audit(user, municipality, "/api/municipality/metrics")

    current_raw = _metrics_data(municipality, start, end)
    out = {"municipality": municipality, **_visible(current_raw, config.K_MIN)}

    sponsors = db().table("sponsors").select("name,type,module:modules(title)").execute().data
    out["sponsors"] = [
        {"name": s["name"], "type": s["type"], "module": (s.get("module") or {}).get("title", "")}
        for s in sponsors
    ]

    if start and end:
        duration = end - start
        previous_start, previous_end = start - duration, start
        previous_raw = _metrics_data(municipality, previous_start, previous_end)
        previous = _visible(previous_raw, config.K_MIN)
        comparison = {}
        for key in ("simulations", "verifications"):
            if key in out and key in previous:
                comparison[key] = {
                    "current": out[key],
                    "previous": previous[key],
                    "change": out[key] - previous[key],
                }
        if "detection_rate" in out and "detection_rate" in previous:
            comparison["detection_rate"] = {
                "current": out["detection_rate"],
                "previous": previous["detection_rate"],
                "change": out["detection_rate"] - previous["detection_rate"],
            }
        if comparison:
            out["comparison"] = comparison
    return out
