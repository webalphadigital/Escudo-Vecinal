from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..core.ratelimit import limiter
from ..services.chatbot import reply

router = APIRouter(prefix="/api/chatbot", tags=["chatbot"])


class ChatMessageIn(BaseModel):
    model_config = {"str_strip_whitespace": True}
    message: str = Field(min_length=2, max_length=1200)
    scope: Literal["citizen", "institutional"] = "citizen"


@router.post("/message", dependencies=[Depends(limiter(12, 60))])
def chatbot_message(body: ChatMessageIn):
    # Deliberately do not persist message text, prompts, or conversation history.
    result = reply(body.message, body.scope)
    return {
        "answer": result["answer"],
        "mode": result["mode"],
        "notice": "No guardamos esta conversación. Si se utiliza IA, la consulta se procesa mediante el proveedor configurado.",
    }
