from fastapi import APIRouter, Depends, HTTPException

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


def _count(table: str, municipality: str, **eq) -> int:
    q = db().table(table).select("id", count="exact").eq("municipality", municipality)
    for k, v in eq.items():
        q = q.eq(k, v)
    return q.limit(1).execute().count or 0


def _authorized_municipality(user: dict) -> str:
    """La institución se obtiene de una habilitación interna, nunca del metadata editable del usuario."""
    rows = (
        db().table("municipality_admins")
        .select("municipality")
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


@router.get("/metrics")
def metrics(user: dict = Depends(require_verified)):
    """Indicadores agregados limitados al municipio asignado por Alpha Digital."""
    municipality = _authorized_municipality(user)
    k = config.K_MIN
    d = db()

    answers = _count("simulation_answers", municipality)
    right = _count("simulation_answers", municipality, correct=True)
    events = _count("analysis_events", municipality)

    out = {"municipality": municipality}
    # No mostrar conteos ni tasas de grupos con menos de K_MIN registros.
    if answers >= k:
        out["simulations"] = answers
        out["detection_rate"] = round(100 * right / answers)
    if events >= k:
        out["verifications"] = events

    # El progreso de módulos no conserva municipio por evento; no se expone
    # un agregado global como si fuera propio de esta institución.
    sponsors = d.table("sponsors").select("name,type,module:modules(title)").execute().data
    out["sponsors"] = [
        {"name": s["name"], "type": s["type"], "module": (s.get("module") or {}).get("title", "")}
        for s in sponsors
    ]

    scams = [
        r for r in (
            d.table("analysis_events").select("category")
            .eq("municipality", municipality).execute().data
        )
    ]
    totals = {}
    for row in scams:
        category = row["category"]
        totals[category] = totals.get(category, 0) + 1
    visible = {name: total for name, total in totals.items() if total >= k}
    total_visible = sum(visible.values())
    if total_visible:
        out["scam_types"] = [
            {"name": name, "value": round(100 * count / total_visible)}
            for name, count in sorted(visible.items(), key=lambda item: -item[1])
        ]

    return out
