import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

_hits = defaultdict(deque)


def limiter(max_calls: int, window: int):
    """Límite simple en memoria por IP y ruta. Sirve para demo y una sola instancia.
    Con varias instancias o detrás de un proxy, usar Redis o el límite del proveedor."""

    def dep(request: Request):
        ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "?")).split(",")[0].strip()
        q = _hits[(request.url.path, ip)]
        now = time.time()
        while q and now - q[0] > window:
            q.popleft()
        if len(q) >= max_calls:
            raise HTTPException(429, "Demasiados intentos. Probá de nuevo en un momento.")
        q.append(now)

    return dep
