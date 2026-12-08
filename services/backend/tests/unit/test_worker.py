from __future__ import annotations

from pydantic import SecretStr

from eeip.core.config import Settings
from eeip.worker import PING_TASK, celery_config, create_celery


def test_d14_broker_settings() -> None:
    conf = celery_config(
        Settings(broker_url=SecretStr("redis://eeip:pw@valkey:6379/0"), celery_visibility_timeout=9000)
    )
    assert conf["task_acks_late"] is True
    assert conf["task_reject_on_worker_lost"] is True
    assert conf["worker_prefetch_multiplier"] == 1
    assert conf["task_ignore_result"] is True
    assert conf["broker_transport_options"] == {"visibility_timeout": 9000}
    assert conf["accept_content"] == ["json"]


def test_ping_task_keeps_its_result_others_do_not() -> None:
    app = create_celery(Settings())
    app.conf.task_always_eager = True
    task = app.tasks[PING_TASK]
    assert task.ignore_result is False
    reply = task.delay("m1").get(timeout=5)
    assert reply["reply"] == "pong" and reply["echo"] == "m1"
