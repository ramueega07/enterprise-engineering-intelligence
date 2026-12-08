"""OpenTelemetry SDK setup (in-process; no collector in M1)."""

from __future__ import annotations

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor, SpanExporter

from eeip.core.config import Settings

_provider: TracerProvider | None = None


def setup_tracer_provider(settings: Settings, exporter: SpanExporter | None = None) -> TracerProvider:
    """Create (once) the process tracer provider. `exporter` lets tests capture spans in memory."""
    global _provider
    if _provider is None:
        _provider = TracerProvider(resource=Resource.create({"service.name": settings.service_name}))
        if exporter is None and settings.otel_exporter == "console":
            exporter = ConsoleSpanExporter()
        if exporter is not None:
            _provider.add_span_processor(SimpleSpanProcessor(exporter))
        trace.set_tracer_provider(_provider)
    elif exporter is not None:
        _provider.add_span_processor(SimpleSpanProcessor(exporter))
    return _provider


def instrument_httpx(provider: TracerProvider) -> None:
    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

    instrumentor = HTTPXClientInstrumentor()
    if not instrumentor.is_instrumented_by_opentelemetry:
        instrumentor.instrument(tracer_provider=provider)


def instrument_sqlalchemy(provider: TracerProvider) -> None:
    """Instrument SQLAlchemy globally; must run before engines are created (verified in E2)."""
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

    instrumentor = SQLAlchemyInstrumentor()
    if not instrumentor.is_instrumented_by_opentelemetry:
        instrumentor.instrument(tracer_provider=provider)
