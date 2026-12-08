"""Validation of the §1.6 Ryuk workaround (TECH_DECISIONS.md) on any Docker host, including the CI runner.

    uv run python tests/ryuk_validation.py

Not collected by pytest. The workaround itself (`ensure_reaper` in conftest.py) is used unchanged. Three checks, each in
its own child process (the reaper is per process):

1. recovery — fault injection: the first reaper start really creates the reaper container, then is made to fail with
   `ConnectionError` and left half-created (the Docker Desktop race state). `ensure_reaper` must delete exactly that
   reaper by name and succeed on a retry. A PostgreSQL container is started and the child is then killed: the
   RECOVERED reaper must remove the orphan (proves recovery yields a working reaper).
2. normal exit — the container is stopped as the pytest fixture does (context manager); nothing is left behind.
3. abrupt kill — the child is killed while a PostgreSQL container runs; Ryuk must remove the orphan.

Note: on a normal interpreter exit testcontainers' own atexit hook stops Ryuk, so containers that were never stopped
are not reaped; the fixture therefore always stops its container. This is testcontainers behaviour, unchanged by §1.6.

Containers are only ever looked up by exact name (`containers.get`), never by list filters.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
CLEANUP_TIMEOUT_S = 60


def child(mode: str) -> None:
    sys.path.insert(0, str(BACKEND))
    from testcontainers.community.postgres import PostgresContainer
    from testcontainers.core.container import Reaper
    from testcontainers.core.labels import SESSION_ID

    from tests.conftest import PG_PRIMARY, ensure_reaper

    injected = {"done": False}
    if mode == "recovery":
        original = Reaper._create_instance.__func__  # type: ignore[attr-defined]

        def flaky(cls: type[Reaper]) -> Reaper:
            instance = original(cls)
            if not injected["done"]:
                injected["done"] = True
                Reaper._instance = None  # leave it half-created, as after the real race
                raise ConnectionError("injected: port mapping for container and port 8080 is not available")
            return instance

        Reaper._create_instance = classmethod(flaky)  # type: ignore[method-assign]

    retries = ensure_reaper()
    pg = PostgresContainer(PG_PRIMARY, driver=None).start()
    report = {
        "session_id": SESSION_ID,
        "reaper": f"testcontainers-ryuk-{SESSION_ID}",
        "retries": retries,
        "fault_injected": injected["done"],
        "postgres": pg.get_wrapped_container().name,
    }
    print("REPORT " + json.dumps(report), flush=True)
    if mode == "exit":
        pg.stop()  # as the pytest fixture's context manager does
        return
    time.sleep(600)  # recovery and kill: wait to be killed


def gone(name: str) -> tuple[bool, float]:
    import docker
    import docker.errors

    client = docker.from_env()
    start = time.monotonic()
    while time.monotonic() - start < CLEANUP_TIMEOUT_S:
        try:
            client.containers.get(name)
        except docker.errors.NotFound:
            return True, round(time.monotonic() - start, 1)
        time.sleep(1)
    return False, CLEANUP_TIMEOUT_S


def run(mode: str) -> bool:
    proc = subprocess.Popen(
        [sys.executable, __file__, "--child", mode],
        cwd=BACKEND,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    report = None
    assert proc.stdout is not None
    for line in proc.stdout:
        if line.startswith("REPORT "):
            report = json.loads(line[7:])
            break
    if report is None:
        proc.wait(timeout=60)
        print(f"FAIL | {mode} | child produced no report (exit {proc.returncode})")
        return False
    if mode != "exit":
        proc.kill()  # SIGKILL on Linux, TerminateProcess on Windows
    proc.wait(timeout=120)
    pg_gone, pg_s = gone(report["postgres"])
    reaper_gone, reaper_s = gone(report["reaper"])
    ok = pg_gone and reaper_gone
    if mode == "recovery":
        ok = ok and report["fault_injected"] and report["retries"] >= 1
    print(
        f"{'PASS' if ok else 'FAIL'} | {mode} | retries={report['retries']} fault_injected={report['fault_injected']} "
        f"postgres_removed={pg_gone} after {pg_s}s reaper_removed={reaper_gone} after {reaper_s}s",
        flush=True,
    )
    return ok


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        child(sys.argv[2])
        return 0
    results = [run(mode) for mode in ("recovery", "exit", "kill")]
    print(f"SUMMARY | {sum(results)}/{len(results)} passed", flush=True)
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
