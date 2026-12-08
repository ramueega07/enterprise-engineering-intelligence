"""Correlation IDs: accept a well-formed inbound `X-Correlation-ID` or generate one, expose it to logs and responses."""

from __future__ import annotations

import re
import uuid
from contextvars import ContextVar

from starlette.types import ASGIApp, Message, Receive, Scope, Send

HEADER = "x-correlation-id"
_VALID = re.compile(r"^[A-Za-z0-9-]{8,64}$")
_current: ContextVar[str | None] = ContextVar("correlation_id", default=None)


def current_correlation_id() -> str | None:
    return _current.get()


def new_correlation_id() -> str:
    return str(uuid.uuid7())


def accept_or_generate(value: str | None) -> str:
    """Untrusted inbound values are used only if they match a strict format; otherwise a new ID is generated."""
    if value and _VALID.fullmatch(value):
        return value
    return new_correlation_id()


class CorrelationIdMiddleware:
    """Pure ASGI middleware (does not buffer responses, so SSE streams are unaffected)."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        inbound = None
        for name, value in scope.get("headers", []):
            if name.decode("latin-1").lower() == HEADER:
                inbound = value.decode("latin-1")
                break
        correlation_id = accept_or_generate(inbound)
        token = _current.set(correlation_id)

        async def send_with_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = [(k, v) for k, v in message.get("headers", []) if k.lower() != HEADER.encode()]
                headers.append((HEADER.encode(), correlation_id.encode()))
                message["headers"] = headers
            await send(message)

        try:
            await self.app(scope, receive, send_with_header)
        finally:
            _current.reset(token)
