"""Forwarding-layer diagnostics for the D32-A1 acceptance tests (IP-1 to IP-12) and the SSE smoke test (§2.7.1).

Mounted only when `EEIP_DIAGNOSTICS_ENABLED=true`, and excluded from the OpenAPI document. Values that could be
secret are never echoed: the ingress marker is reported only as present/absent, and cookies and the CSRF header
are reported as SHA-256 digests so tests can compare them without the endpoint returning them.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import time
from collections.abc import AsyncIterator

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/_diag", include_in_schema=False)

MARKER_HEADER = "x-eeip-ingress-token"
NO_STORE = {"Cache-Control": "private, no-store"}


def _digest(value: str | None) -> str | None:
    return hashlib.sha256(value.encode()).hexdigest() if value is not None else None


@router.api_route("/client-ip", methods=["GET", "POST"])
async def client_ip(request: Request) -> dict[str, object]:
    headers = request.headers
    return {
        "client_ip": request.client.host if request.client else None,
        "method": request.method,
        "x_forwarded_for": headers.get("x-forwarded-for"),
        "x_real_ip": headers.get("x-real-ip"),
        "forwarded": headers.get("forwarded"),
        "ingress_marker_present": MARKER_HEADER in headers,
        "cookie_sha256": _digest(headers.get("cookie")),
        "csrf_sha256": _digest(headers.get("x-csrf-token")),
        "body_sha256": _digest((await request.body()).decode("utf-8", "replace")) if request.method == "POST" else None,
    }


@router.get("/sse")
async def sse(
    count: int = Query(default=5, ge=1, le=20), interval: float = Query(default=1.0, ge=0.1, le=5.0)
) -> StreamingResponse:
    async def events() -> AsyncIterator[bytes]:
        yield b": keep-alive\n\n"
        start = time.monotonic()
        for n in range(count):
            payload = json.dumps({"n": n, "server_elapsed_s": round(time.monotonic() - start, 3)})
            yield f"event: tick\ndata: {payload}\n\n".encode()
            if n < count - 1:
                await asyncio.sleep(interval)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "private, no-store, no-transform", "X-Accel-Buffering": "no"},
    )
