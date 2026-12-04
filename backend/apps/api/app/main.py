from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .core import config
from .routers import analyze, auth, certificate, chatbot, modules, municipality, simulations

app = FastAPI(title="Escudo Vecinal API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_origin_regex=config.CORS_ORIGIN_REGEX,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    msg = exc.detail if isinstance(exc.detail, str) else "Error"
    return JSONResponse({"message": msg}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse({"message": "Datos inválidos. Revisá los campos enviados."}, status_code=422)


for r in (auth, analyze, modules, simulations, certificate, municipality, chatbot):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    return {"ok": True}
