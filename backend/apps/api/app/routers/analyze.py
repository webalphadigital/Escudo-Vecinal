from typing import Optional

from fastapi import APIRouter, Depends

from ..core.deps import db, get_optional_user, verified_municipality_for_user
from ..core.ratelimit import limiter
from ..schemas.schemas import AnalyzeIn
from ..services import ai
from ..services.analyzer import analyze, merge

router = APIRouter(prefix="/api", tags=["analyze"])


@router.post("/analyze", dependencies=[Depends(limiter(20, 60))])
def analyze_message(body: AnalyzeIn, user: Optional[dict] = Depends(get_optional_user)):
    base = analyze(body.text)
    result = merge(base, ai.refine(body.text, body.channel, base))
    # Estadística anónima: NUNCA se guarda el texto, solo categoría, riesgo, canal y municipio.
    try:
        db().table("analysis_events").insert({
            "category": base["category"],
            "risk": result["risk"],
            "channel": body.channel,
            "municipality": verified_municipality_for_user(user),
        }).execute()
    except Exception:
        pass
    return {k: result[k] for k in ("risk", "title", "signals", "advice", "action")}
