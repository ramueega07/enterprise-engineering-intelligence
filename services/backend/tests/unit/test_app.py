from __future__ import annotations

import hashlib
from collections.abc import Iterator

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from eeip.core.config import Settings
from eeip.core.telemetry import setup_tracer_provider
from eeip.main import create_app, openapi_document


@pytest.fixture
def client() -> Iterator[TestClient]:
    app = create_app(Settings(diagnostics_enabled=True))
    boom = APIRouter()

    @boom.get("/api/v1/_test/boom")
    async def _boom() -> None:
        raise RuntimeError("internal detail postgresql://u:secretpw@db/x")

    app.include_router(boom)
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


def test_healthz(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["x-correlation-id"]


def test_readyz_without_dependencies_is_503(client: TestClient) -> None:
    response = client.get("/readyz")
    assert response.status_code == 503
    assert response.json()["checks"] == {"database": "unavailable", "broker": "unavailable"}


def test_correlation_id_is_echoed_when_valid(client: TestClient) -> None:
    response = client.get("/healthz", headers={"X-Correlation-ID": "abc-12345678"})
    assert response.headers["x-correlation-id"] == "abc-12345678"


def test_not_found_is_problem_json(client: TestClient) -> None:
    response = client.get("/api/v1/does-not-exist", headers={"X-Correlation-ID": "abc-12345678"})
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body["status"] == 404 and body["title"] == "Not Found" and body["correlation_id"] == "abc-12345678"


def test_validation_error_is_problem_json(client: TestClient) -> None:
    response = client.get("/api/v1/_diag/sse", params={"count": 0})
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["errors"]


def test_unhandled_error_hides_details(client: TestClient) -> None:
    response = client.get("/api/v1/_test/boom")
    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    assert "secretpw" not in response.text and "internal detail" not in response.text
    assert response.headers["x-correlation-id"]


def test_diagnostics_disabled_by_default() -> None:
    with TestClient(create_app(Settings())) as c:
        assert c.get("/api/v1/_diag/client-ip").status_code == 404


def test_client_ip_never_echoes_marker_or_cookie(client: TestClient) -> None:
    response = client.post(
        "/api/v1/_diag/client-ip",
        headers={"X-EEIP-Ingress-Token": "m" * 64, "Cookie": "session=abc", "X-CSRF-Token": "csrf-1"},
        content=b"payload",
    )
    body = response.json()
    assert response.status_code == 200
    assert body["ingress_marker_present"] is True
    assert "m" * 64 not in response.text and "session=abc" not in response.text
    assert body["cookie_sha256"] == hashlib.sha256(b"session=abc").hexdigest()
    assert body["csrf_sha256"] == hashlib.sha256(b"csrf-1").hexdigest()


def test_sse_headers_and_events(client: TestClient) -> None:
    with client.stream("GET", "/api/v1/_diag/sse", params={"count": 3, "interval": 0.1}) as response:
        body = "".join(response.iter_text())
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "private, no-store, no-transform"
    assert response.headers["x-accel-buffering"] == "no"
    assert body.count("event: tick") == 3


def test_fastapi_requests_produce_spans() -> None:
    exporter = InMemorySpanExporter()
    settings = Settings(diagnostics_enabled=True)
    setup_tracer_provider(settings, exporter)
    with TestClient(create_app(settings)) as c:
        c.get("/api/v1/_diag/client-ip")
        c.get("/healthz")  # excluded from tracing
    names = [span.name for span in exporter.get_finished_spans()]
    assert any("/api/v1/_diag/client-ip" in name for name in names)
    assert not any("healthz" in name for name in names)


def test_openapi_document_excludes_internal_routes() -> None:
    document = openapi_document()
    assert document["info"] == {"title": "EEIP API", "version": "0.1.0"}
    paths = document.get("paths", {})
    assert isinstance(paths, dict)
    assert "/api/v1/_diag/client-ip" not in paths
    assert "/healthz" not in paths
