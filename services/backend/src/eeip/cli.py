"""Operational commands: `python -m eeip.cli <command>`.

- `export-openapi PATH` — write the OpenAPI document used to generate `packages/api-client`.
- `ping-worker`        — send the M1 test task and wait for the worker's reply (Celery round trip).
- `set-role-passwords` — set LOGIN passwords for the runtime roles from the environment (run as `eeip_migrator`
                          after `alembic upgrade`; passwords are never stored in migrations).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path


def export_openapi(path: str) -> int:
    from eeip.main import openapi_document

    Path(path).write_text(
        json.dumps(openapi_document(), indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"wrote {path}")
    return 0


def ping_worker(timeout: float) -> int:
    from eeip.worker import PING_TASK, celery_app

    started = time.monotonic()
    result = celery_app.send_task(PING_TASK, args=["m1"])
    reply = result.get(timeout=timeout)
    print(json.dumps({"task_id": result.id, "reply": reply, "round_trip_s": round(time.monotonic() - started, 3)}))
    return 0 if reply.get("reply") == "pong" and reply.get("echo") == "m1" else 1


ROLE_PASSWORD_ENV = {"eeip_api": "EEIP_API_DB_PASSWORD", "eeip_worker": "EEIP_WORKER_DB_PASSWORD"}


async def _set_role_passwords() -> int:
    import asyncpg

    url = os.environ["EEIP_MIGRATION_DATABASE_URL"].replace("postgresql+asyncpg://", "postgresql://", 1)
    conn = await asyncpg.connect(url)
    try:
        for role, env in ROLE_PASSWORD_ENV.items():
            password = os.environ.get(env, "")
            if len(password) < 24:
                print(f"{env} missing or shorter than 24 characters", file=sys.stderr)
                return 1
            # ALTER ROLE cannot take bind parameters; quote_literal is done server-side by format().
            statement = await conn.fetchval(
                "SELECT format('ALTER ROLE %I PASSWORD %L', $1::text, $2::text)", role, password
            )
            await conn.execute(statement)
            print(f"password set for {role}")
    finally:
        await conn.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="eeip.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    exp = sub.add_parser("export-openapi")
    exp.add_argument("path")
    ping = sub.add_parser("ping-worker")
    ping.add_argument("--timeout", type=float, default=30.0)
    sub.add_parser("set-role-passwords")
    args = parser.parse_args(argv)
    if args.command == "export-openapi":
        return export_openapi(args.path)
    if args.command == "ping-worker":
        return ping_worker(args.timeout)
    return asyncio.run(_set_role_passwords())


if __name__ == "__main__":
    sys.exit(main())
