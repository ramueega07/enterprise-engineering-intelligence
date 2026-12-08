"""Worker entrypoint (D1): `celery -A eeip.worker worker`.

D14 broker settings: late acknowledgement, re-delivery when a worker dies, prefetch 1, results ignored by default,
and a broker visibility timeout longer than the longest job. Generation-fenced job rows (the other half of D14)
arrive with the jobs module; the broker settings are fixed here.
"""

from __future__ import annotations

import socket
from typing import Any

from celery import Celery
from celery.signals import setup_logging, worker_process_init

from eeip.core.config import Settings, get_settings
from eeip.core.logging import configure_logging
from eeip.core.telemetry import setup_tracer_provider

PING_TASK = "eeip.diagnostics.ping"


def celery_config(settings: Settings) -> dict[str, Any]:
    broker = settings.broker_url.get_secret_value() if settings.broker_url else "memory://"
    return {
        "broker_url": broker,
        # A result backend exists only for the diagnostic ping round trip; every other task ignores results.
        "result_backend": broker if settings.broker_url else "cache+memory://",
        "result_expires": 300,
        "task_ignore_result": True,
        "task_acks_late": True,
        "task_reject_on_worker_lost": True,
        "worker_prefetch_multiplier": 1,
        "broker_transport_options": {"visibility_timeout": settings.celery_visibility_timeout},
        "result_backend_transport_options": {"visibility_timeout": settings.celery_visibility_timeout},
        "broker_connection_retry_on_startup": True,
        "task_serializer": "json",
        "result_serializer": "json",
        "accept_content": ["json"],
        "worker_hijack_root_logger": False,
        "worker_send_task_events": False,
        "task_send_sent_event": False,
    }


def create_celery(settings: Settings | None = None) -> Celery:
    settings = settings or get_settings()
    app = Celery("eeip")
    app.conf.update(celery_config(settings))

    @app.task(name=PING_TASK, ignore_result=False, shared=False)
    def ping(payload: str = "ping") -> dict[str, str]:
        """M1 test task: proves the API → broker → worker → result round trip."""
        return {"reply": "pong", "echo": payload, "worker": socket.gethostname()}

    return app


celery_app = create_celery()
app = celery_app  # `celery -A eeip.worker` looks for `app`/`celery`


@setup_logging.connect
def _configure_logging(**_: Any) -> None:
    configure_logging(get_settings().log_level)


@worker_process_init.connect(weak=False)
def _init_telemetry(**_: Any) -> None:
    # Instrument after the prefork fork, in each child process (E4).
    from opentelemetry.instrumentation.celery import CeleryInstrumentor

    from eeip.core.telemetry import instrument_httpx, instrument_sqlalchemy

    provider = setup_tracer_provider(get_settings())
    instrument_sqlalchemy(provider)
    instrument_httpx(provider)
    instrumentor = CeleryInstrumentor()
    if not instrumentor.is_instrumented_by_opentelemetry:
        instrumentor.instrument(tracer_provider=provider)
