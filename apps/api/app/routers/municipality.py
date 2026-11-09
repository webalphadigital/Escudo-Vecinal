from fastapi import APIRouter

from ..core import config
from ..core.deps import db

router = APIRouter(prefix="/api/municipality", tags=["municipality"])

ACTION_BY_CATEGORY = {
    "Falso banco / token": "Campaña con bancos",
    "Familiar con número nuevo": "Taller para adultos mayores",
    "Premios falsos": "Campaña en redes",
    "Compras online": "Taller de compras seguras",
    "Enlaces sospechosos": "Campaña sobre enlaces falsos",
    "Pedido de dinero": "Charla de prevención",
}


def _count(table: str, **eq) -> int:
    q = db().table(table).select("id", count="exact")
    for k, v in eq.items():
        q = q.eq(k, v)
    return q.limit(1).execute().count or 0


@router.get("/metrics")
def metrics():
    """Solo agregados. Los grupos con menos de K_MIN personas/eventos no se muestran."""
    k = config.K_MIN
    d = db()
    users = d.table("profiles").select("id", count="exact").limit(1).execute().count or 0
    answers = _count("simulation_answers")
    right = _count("simulation_answers", correct=True)
    events = _count("analysis_events")
    certs = _count("certificates")

    out = {"neighbors": users, "simulations": answers, "verifications": events, "certified": certs}
    if answers >= k:
        out["detection_rate"] = round(100 * right / answers)

    sponsors = d.table("sponsors").select("name,type,module:modules(title)").execute().data
    out["sponsors"] = [
        {"name": s["name"], "type": s["type"], "module": (s.get("module") or {}).get("title", "")} for s in sponsors
    ]

    if users >= k:
        mods = d.table("v_module_completion").select("title,completed").order("position").execute().data
        out["modules"] = [{"name": m["title"], "value": round(100 * m["completed"] / users)} for m in mods]

    scams = [r for r in d.table("v_scam_types").select("category,total").execute().data if r["total"] >= k]
    tot = sum(r["total"] for r in scams)
    if tot:
        out["scam_types"] = [
            {"name": r["category"], "value": round(100 * r["total"] / tot)}
            for r in sorted(scams, key=lambda r: -r["total"])
        ]

    zones = {}
    for r in d.table("v_zone_topics").select("municipality,category,total").execute().data:
        z = zones.setdefault(r["municipality"], {"sum": 0, "top": ("", 0)})
        z["sum"] += r["total"]
        if r["total"] > z["top"][1]:
            z["top"] = (r["category"], r["total"])
    out["zones"] = [
        {"zone": name, "topic": z["top"][0], "action": ACTION_BY_CATEGORY.get(z["top"][0], "Taller presencial")}
        for name, z in zones.items() if z["sum"] >= k
    ]
    return out
