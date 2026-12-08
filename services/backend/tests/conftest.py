"""Shared fixtures. Integration fixtures start PostgreSQL with testcontainers (Ryuk enabled, §1.6)."""

from __future__ import annotations

import os
import secrets
import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parents[1]
INITDB_DIR = REPO_ROOT / "infrastructure" / "docker" / "postgres" / "initdb"

# docs/TECH_DECISIONS.md §1.1 — primary and minimum CI baselines, by tag and digest.
PG_PRIMARY = "pgvector/pgvector:0.8.7-pg18@sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782"
PG_MINIMUM = "pgvector/pgvector:0.8.1-pg18@sha256:508c5290cda481d4f5f846446a26e9c1b804766828a394a5861de1b348a18b4c"
PG_IMAGES = {"primary": PG_PRIMARY, "minimum": PG_MINIMUM}

# §1.6 condition 2: at most five retries after the first attempt, back-off 0.5 s x attempt number.
REAPER_MAX_RETRIES = 5


class ReaperStartupError(RuntimeError):
    pass


def ensure_reaper() -> int:
    """Start this process's Ryuk reaper, recovering from the Docker Desktop port-read race (§1.6).

    Returns the number of retries used. Only this process's own half-created reaper is ever removed, found by
    its exact name `testcontainers-ryuk-<SESSION_ID>` with a direct lookup (no list filters, no pattern match).
    """
    import docker
    import docker.errors
    from testcontainers.core.container import Reaper
    from testcontainers.core.labels import SESSION_ID

    if os.environ.get("TESTCONTAINERS_RYUK_DISABLED", "").strip().lower() in {"1", "true", "yes"}:
        raise ReaperStartupError("TESTCONTAINERS_RYUK_DISABLED is set; Ryuk must stay enabled (§1.6)")

    reaper_name = f"testcontainers-ryuk-{SESSION_ID}"
    last_exc: Exception | None = None
    for retry in range(REAPER_MAX_RETRIES + 1):
        if retry:
            time.sleep(0.5 * retry)
        try:
            Reaper.get_instance()
            return retry
        except ConnectionError as exc:
            last_exc = exc
            Reaper.delete_instance()  # stops the half-created reaper (auto-removed)
            try:
                docker.from_env().containers.get(reaper_name).remove(force=True)
            except docker.errors.NotFound:
                pass
    raise ReaperStartupError(
        f"Ryuk reaper {reaper_name} could not be started after {REAPER_MAX_RETRIES} retries; last error: {last_exc!r}"
    )


@pytest.fixture(scope="session")
def reaper() -> int:
    try:
        return ensure_reaper()
    except ReaperStartupError as exc:
        pytest.fail(str(exc), pytrace=False)


@dataclass(frozen=True)
class PostgresInstance:
    image: str
    host: str
    port: int
    superuser_url: str
    migrator_url: str
    database: str
    migrator_password: str

    def url_for(self, user: str, password: str) -> str:
        return f"postgresql://{user}:{password}@{self.host}:{self.port}/{self.database}"


def selected_pg_image() -> str:
    key = os.environ.get("EEIP_TEST_PG_BASELINE", "primary")
    if key not in PG_IMAGES:
        raise ValueError(f"EEIP_TEST_PG_BASELINE must be one of {sorted(PG_IMAGES)}")
    return PG_IMAGES[key]


@pytest.fixture(scope="session")
def postgres(reaper: int) -> Iterator[PostgresInstance]:
    """PostgreSQL bootstrapped by the real init script (`10-bootstrap.sh`), as in Compose."""
    from testcontainers.community.postgres import PostgresContainer

    image = selected_pg_image()
    migrator_password = secrets.token_urlsafe(24)
    container = (
        PostgresContainer(
            image, driver=None, username="postgres", password=secrets.token_urlsafe(24), dbname="postgres"
        )
        .with_env("EEIP_DB_NAME", "eeip")
        .with_env("EEIP_MIGRATOR_DB_PASSWORD", migrator_password)
        .with_volume_mapping(str(INITDB_DIR), "/docker-entrypoint-initdb.d", "ro")
    )
    with container as pg:
        host = pg.get_container_host_ip()
        port = int(pg.get_exposed_port(5432))
        yield PostgresInstance(
            image=image,
            host=host,
            port=port,
            superuser_url=pg.get_connection_url(),
            migrator_url=f"postgresql://eeip_migrator:{migrator_password}@{host}:{port}/eeip",
            database="eeip",
            migrator_password=migrator_password,
        )


def alembic_config(database_url: str):
    from alembic.config import Config

    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.attributes["database_url"] = database_url
    cfg.attributes["configure_logger"] = False
    return cfg
