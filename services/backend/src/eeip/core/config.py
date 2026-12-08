"""Runtime configuration, read from environment variables only (no settings library is in the approved baseline)."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, SecretStr


class Settings(BaseModel, frozen=True):
    service_name: str = "eeip"
    environment: str = "development"
    log_level: str = "INFO"
    # Connection URLs carry credentials, so they are secrets and never logged.
    database_url: SecretStr | None = None
    broker_url: SecretStr | None = None
    # Diagnostics endpoints (client-IP and SSE smoke tests, §2.7.1) — off unless explicitly enabled.
    diagnostics_enabled: bool = False
    # OpenTelemetry: the SDK runs in-process; no collector in M1. "console" prints spans to stdout.
    otel_exporter: Literal["none", "console"] = "none"
    # Celery broker visibility timeout in seconds; must exceed the longest job (values tuned in M4, OD-7).
    celery_visibility_timeout: int = 7200


def _bool(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def _secret(name: str) -> SecretStr | None:
    value = os.environ.get(name)
    return SecretStr(value) if value else None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    exporter = os.environ.get("EEIP_OTEL_EXPORTER", "none").strip().lower()
    return Settings(
        service_name=os.environ.get("EEIP_SERVICE_NAME", "eeip"),
        environment=os.environ.get("EEIP_ENVIRONMENT", "development"),
        log_level=os.environ.get("EEIP_LOG_LEVEL", "INFO").upper(),
        database_url=_secret("EEIP_DATABASE_URL"),
        broker_url=_secret("EEIP_BROKER_URL"),
        diagnostics_enabled=_bool(os.environ.get("EEIP_DIAGNOSTICS_ENABLED")),
        otel_exporter="console" if exporter == "console" else "none",
        celery_visibility_timeout=int(os.environ.get("EEIP_CELERY_VISIBILITY_TIMEOUT", "7200")),
    )
