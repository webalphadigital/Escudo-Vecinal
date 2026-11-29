from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from ..core.deps import db, get_optional_user, verified_municipality_for_user
from ..core.ratelimit import limiter
from ..schemas.schemas import AnswerIn

router = APIRouter(prefix="/api/simulations", tags=["simulations"])


@router.get("")
def list_simulations():
    # La respuesta correcta nunca sale del backend en este listado.
    rows = db().table("simulations").select("id,sender,message,options").order("position").execute().data
    return [{"id": r["id"], "from": r["sender"], "message": r["message"], "options": r["options"]} for r in rows]


@router.post("/{sim_id}/answer", dependencies=[Depends(limiter(60, 60))])
def answer(sim_id: str, body: AnswerIn, user: Optional[dict] = Depends(get_optional_user)):
    rows = db().table("simulations").select("*").eq("id", sim_id).limit(1).execute().data
    if not rows:
        raise HTTPException(404, "Simulación no encontrada")
    sim = rows[0]
    if body.option >= len(sim["options"]):
        raise HTTPException(422, "Opción inválida")
    correct = body.option == sim["correct_option"]
    try:  # estadística anónima: sin id de usuario
        db().table("simulation_answers").insert({
            "simulation_id": sim_id, "correct": correct,
            "municipality": verified_municipality_for_user(user),
        }).execute()
    except Exception:
        pass
    return {
        "correct": correct,
        "correct_option": sim["correct_option"],
        "feedback": sim["feedback_ok"] if correct else sim["feedback_bad"],
    }
