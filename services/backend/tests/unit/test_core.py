from __future__ import annotations

import json
import logging
import uuid

import pytest

from eeip.core import config as config_module
from eeip.core.correlation import _current, accept_or_generate
from eeip.core.logging import REDACTED, JsonFormatter, redact_text
from eeip.db.ids import new_id


def test_settings_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EEIP_DATABASE_URL", "postgresql://eeip_api:s3cr3t-value@postgres:5432/eeip")
    monkeypatch.setenv("EEIP_DIAGNOSTICS_ENABLED", "true")
    monkeypatch.setenv("EEIP_OTEL_EXPORTER", "console")
    config_module.get_settings.cache_clear()
    try:
        settings = config_module.get_settings()
    finally:
        config_module.get_settings.cache_clear()
    assert settings.diagnostics_enabled is True
    assert settings.otel_exporter == "console"
    assert settings.database_url is not None
    assert "s3cr3t-value" not in repr(settings)
    assert settings.celery_visibility_timeout == 7200


def test_settings_defaults_are_safe() -> None:
    settings = config_module.Settings()
    assert settings.diagnostics_enabled is False
    assert settings.otel_exporter == "none"


@pytest.mark.parametrize(
    ("inbound", "accepted"),
    [
        ("abcdef12-3456", True),
        ("short", False),
        ("bad value with spaces", False),
        ("x" * 65, False),
        (None, False),
    ],
)
def test_correlation_id_validation(inbound: str | None, accepted: bool) -> None:
    result = accept_or_generate(inbound)
    assert (result == inbound) is accepted
    if not accepted:
        assert uuid.UUID(result).version == 7


def _format(record_kwargs: dict[str, object], message: str = "hello") -> dict[str, object]:
    record = logging.makeLogRecord({"name": "t", "levelname": "INFO", "msg": message, **record_kwargs})
    return json.loads(JsonFormatter().format(record))


def test_json_log_includes_correlation_id() -> None:
    token = _current.set("corr-12345678")
    try:
        payload = _format({})
    finally:
        _current.reset(token)
    assert payload["correlation_id"] == "corr-12345678"
    assert payload["message"] == "hello"


def test_json_log_redacts_secrets() -> None:
    payload = _format(
        {"ingress_token": "marker-value", "password": "pw", "detail": "redis://eeip:brokerpw@valkey:6379/0"},
        message="connect postgresql://eeip_api:dbpw@postgres/eeip",
    )
    rendered = json.dumps(payload)
    for secret in ("marker-value", "brokerpw", "dbpw", '"pw"'):
        assert secret not in rendered
    assert payload["ingress_token"] == REDACTED
    assert redact_text("https://host/path") == "https://host/path"


def test_new_id_is_uuid7_and_ordered() -> None:
    ids = [new_id() for _ in range(100)]
    assert all(i.version == 7 for i in ids)
    assert ids == sorted(ids)
