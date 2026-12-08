"""Liveness (`/healthz`) and readiness (`/readyz`) probes; not reachable through the ingress (it forwards /api)."""

from __future__ import annotations

import asyncio
import logging

import redis.asyncio as aioredis
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

router = APIRouter(include_in_schema=False)
logger = logging.getLogger("eeip.health")
_TIMEOUT_S = 2.0


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


async def _check_database(request: Request) -> bool:
    engine = getattr(request.app.state, "engine", None)
    if engine is None:
        return False
    async with asyncio.timeout(_TIMEOUT_S), engine.connect() as conn:
        return (await conn.execute(text("SELECT 1"))).scalar_one() == 1


async def _check_broker(request: Request) -> bool:
    broker_url = getattr(request.app.state, "broker_url", None)
    if broker_url is None:
        return False
    client = aioredis.Redis.from_url(broker_url, socket_timeout=_TIMEOUT_S, socket_connect_timeout=_TIMEOUT_S)
    try:
        async with asyncio.timeout(_TIMEOUT_S):
            return bool(await client.ping())
    finally:
        await client.aclose()


@router.get("/readyz")
async def readyz(request: Request) -> JSONResponse:
    checks: dict[str, str] = {}
    for name, check in (("database", _check_database), ("broker", _check_broker)):
        try:
            checks[name] = "ok" if await check(request) else "unavailable"
        except Exception as exc:
            # Exception text may contain connection details, so only its type is logged.
            logger.warning("readiness check failed", extra={"check": name, "error_type": type(exc).__name__})
            checks[name] = "unavailable"
    ready = all(v == "ok" for v in checks.values())
    return JSONResponse(
        {"status": "ready" if ready else "not_ready", "checks": checks}, status_code=200 if ready else 503
    )
