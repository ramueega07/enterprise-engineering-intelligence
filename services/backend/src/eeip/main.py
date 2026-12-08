"""API entrypoint (D1): `uvicorn --factory eeip.main:create_app`."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from eeip import __version__
from eeip.api import health
from eeip.api.v1 import diagnostics
from eeip.core.config import Settings, get_settings
from eeip.core.correlation import CorrelationIdMiddleware
from eeip.core.errors import UnhandledErrorMiddleware, install_error_handlers
from eeip.core.logging import configure_logging
from eeip.core.telemetry import instrument_httpx, instrument_sqlalchemy, setup_tracer_provider
from eeip.db.engine import create_engine, create_sessionmaker

API_PREFIX = "/api/v1"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    provider = setup_tracer_provider(settings)
    instrument_sqlalchemy(provider)  # before any engine is created (E2)
    instrument_httpx(provider)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = None
        app.state.broker_url = settings.broker_url.get_secret_value() if settings.broker_url else None
        if settings.database_url is not None:
            app.state.engine = create_engine(settings.database_url.get_secret_value(), application_name="eeip-api")
            app.state.sessionmaker = create_sessionmaker(app.state.engine)
        try:
            yield
        finally:
            if app.state.engine is not None:
                await app.state.engine.dispose()

    app = FastAPI(
        title="EEIP API",
        version=__version__,
        lifespan=lifespan,
        # The OpenAPI document is exported at build time (`python -m eeip.cli export-openapi`), not served.
        openapi_url=None,
        docs_url=None,
        redoc_url=None,
    )
    install_error_handlers(app)
    app.include_router(health.router)

    v1 = APIRouter(prefix=API_PREFIX)
    if settings.diagnostics_enabled:
        v1.include_router(diagnostics.router)
    app.include_router(v1)

    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider, excluded_urls="healthz,readyz")
    app.add_middleware(UnhandledErrorMiddleware)
    # Outermost (added last): every response, including unhandled errors, carries the correlation ID.
    app.add_middleware(CorrelationIdMiddleware)
    return app


def openapi_document(settings: Settings | None = None) -> dict[str, object]:
    from fastapi.openapi.utils import get_openapi

    app = create_app(settings or Settings())
    return get_openapi(title=app.title, version=app.version, routes=app.routes)
