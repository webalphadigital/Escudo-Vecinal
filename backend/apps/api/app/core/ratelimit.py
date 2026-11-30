import ipaddress
import os
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

_hits = defaultdict(deque)


def _client_ip(request: Request) -> str:
    """Use only the address at the trusted edge of the XFF chain.

    TRUSTED_PROXY_HOPS counts trusted proxies that append their immediate
    client's address to the right side of X-Forwarded-For. Untrusted values
    further to the left are ignored.
    """
    try:
        hops = max(0, int(os.environ.get("TRUSTED_PROXY_HOPS", "1")))
    except (TypeError, ValueError):
        hops = 1

    peer = request.client.host if request.client else "?"
    if hops == 0:
        return peer

    forwarded = request.headers.get("x-forwarded-for", "")
    parts = [part.strip() for part in forwarded.split(",") if part.strip()]
    if len(parts) < hops:
        return peer

    candidate = parts[-hops]
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return peer


def limiter(max_calls: int, window: int):
    """Límite simple en memoria por IP y ruta; requiere una sola instancia.
    Con varias instancias, usar Redis o el límite del proveedor."""
    def dep(request: Request):
        ip = _client_ip(request)
        q = _hits[(request.url.path, ip)]
        now = time.time()
        while q and now - q[0] > window:
            q.popleft()
        if len(q) >= max_calls:
            raise HTTPException(429, "Demasiados intentos. Probá de nuevo en un momento.")
        q.append(now)
    return dep
