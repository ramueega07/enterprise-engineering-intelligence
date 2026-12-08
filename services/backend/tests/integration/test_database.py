"""Alembic upgrade/downgrade, roles and extensions, and the D31 transaction helper against real PostgreSQL."""

from __future__ import annotations

import asyncio
import os
import secrets
from collections.abc import AsyncIterator, Sequence

import asyncpg
import pytest
from alembic import command
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from eeip.cli import main as cli_main
from eeip.db.engine import create_engine, create_sessionmaker
from eeip.db.transaction import AuditEvent, AuditWriterMissingError, transaction
from tests.conftest import PostgresInstance, alembic_config

pytestmark = pytest.mark.integration


async def _fetch(url: str, query: str, *args: object) -> list[asyncpg.Record]:
    conn = await asyncpg.connect(url)
    try:
        return await conn.fetch(query, *args)
    finally:
        await conn.close()


async def _state(pg: PostgresInstance) -> dict[str, object]:
    url = pg.superuser_url.rsplit("/", 1)[0] + "/eeip"
    extensions = {
        r["extname"]: r["extversion"] for r in await _fetch(url, "SELECT extname, extversion FROM pg_extension")
    }
    roles = {
        r["rolname"]: dict(r)
        for r in await _fetch(
            url,
            "SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolbypassrls, rolreplication "
            "FROM pg_roles WHERE rolname LIKE 'eeip%'",
        )
    }
    connect = {
        r["rolname"]: r["can_connect"]
        for r in await _fetch(
            url,
            "SELECT rolname, has_database_privilege(rolname, 'eeip', 'CONNECT') AS can_connect FROM pg_roles "
            "WHERE rolname IN ('eeip_api', 'eeip_worker', 'pg_monitor')",
        )
    }
    version = (await _fetch(url, "SHOW server_version"))[0][0]
    return {"extensions": extensions, "roles": roles, "connect": connect, "server_version": version}


@pytest.fixture(scope="module")
def migrated(postgres: PostgresInstance) -> PostgresInstance:
    command.upgrade(alembic_config(postgres.migrator_url), "head")
    return postgres


def test_bootstrap_and_upgrade(migrated: PostgresInstance) -> None:
    state = asyncio.run(_state(migrated))
    print(f"\nPG baseline: image={migrated.image} server_version={state['server_version']} ext={state['extensions']}")
    assert str(state["server_version"]).startswith("18.")
    extensions = state["extensions"]
    assert isinstance(extensions, dict)
    assert {"vector", "pg_trgm", "citext"} <= set(extensions)
    expected_vector = "0.8.7" if "0.8.7-pg18" in migrated.image else "0.8.1"
    assert extensions["vector"] == expected_vector
    roles = state["roles"]
    assert isinstance(roles, dict)
    assert set(roles) == {"eeip_migrator", "eeip_api", "eeip_worker"}
    assert roles["eeip_migrator"]["rolcreaterole"] is True and roles["eeip_migrator"]["rolsuper"] is False
    for role in ("eeip_api", "eeip_worker"):
        attrs = roles[role]
        assert attrs["rolcanlogin"] is True
        assert not any(attrs[k] for k in ("rolsuper", "rolcreatedb", "rolcreaterole", "rolbypassrls", "rolreplication"))
    # CONNECT is explicit: runtime roles have it, PUBLIC (seen through an unrelated role) does not.
    assert state["connect"] == {"eeip_api": True, "eeip_worker": True, "pg_monitor": False}


def test_downgrade_then_upgrade_again(migrated: PostgresInstance) -> None:
    cfg = alembic_config(migrated.migrator_url)
    command.downgrade(cfg, "base")
    state = asyncio.run(_state(migrated))
    roles = state["roles"]
    extensions = state["extensions"]
    assert isinstance(roles, dict) and isinstance(extensions, dict)
    assert set(roles) == {"eeip_migrator"}
    assert set(extensions) == {"plpgsql", "vector"}  # vector belongs to the privileged bootstrap
    command.upgrade(cfg, "head")
    state = asyncio.run(_state(migrated))
    roles = state["roles"]
    assert isinstance(roles, dict)
    assert set(roles) == {"eeip_migrator", "eeip_api", "eeip_worker"}


def test_runtime_role_passwords_and_privileges(migrated: PostgresInstance, monkeypatch: pytest.MonkeyPatch) -> None:
    api_pw, worker_pw = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    monkeypatch.setenv("EEIP_MIGRATION_DATABASE_URL", migrated.migrator_url)
    monkeypatch.setenv("EEIP_API_DB_PASSWORD", api_pw)
    monkeypatch.setenv("EEIP_WORKER_DB_PASSWORD", worker_pw)
    assert cli_main(["set-role-passwords"]) == 0

    async def check() -> None:
        conn = await asyncpg.connect(migrated.url_for("eeip_api", api_pw))
        try:
            assert await conn.fetchval("SELECT current_user") == "eeip_api"
            with pytest.raises(asyncpg.InsufficientPrivilegeError):
                await conn.execute("CREATE TABLE m1_should_fail (id int)")
        finally:
            await conn.close()

    asyncio.run(check())


# --- D31 transaction helper -------------------------------------------------------------------------------------


@pytest.fixture
async def sessionmaker(migrated: PostgresInstance) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    engine = create_engine(migrated.migrator_url, application_name="eeip-test")
    async with engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS m1_tx_change, m1_tx_audit"))
        await conn.execute(text("CREATE TABLE m1_tx_change (id int PRIMARY KEY)"))
        await conn.execute(text("CREATE TABLE m1_tx_audit (action text NOT NULL CHECK (action <> 'reject'))"))
    try:
        yield create_sessionmaker(engine)
    finally:
        async with engine.begin() as conn:
            await conn.execute(text("DROP TABLE IF EXISTS m1_tx_change, m1_tx_audit"))
        await engine.dispose()


async def _audit_writer(session: AsyncSession, events: Sequence[AuditEvent]) -> None:
    for event in events:
        await session.execute(text("INSERT INTO m1_tx_audit (action) VALUES (:a)"), {"a": event.action})


async def _counts(sm: async_sessionmaker[AsyncSession]) -> tuple[int, int]:
    async with sm() as s:
        change = (await s.execute(text("SELECT count(*) FROM m1_tx_change"))).scalar_one()
        audit = (await s.execute(text("SELECT count(*) FROM m1_tx_audit"))).scalar_one()
    return change, audit


async def test_change_and_audit_commit_together(sessionmaker: async_sessionmaker[AsyncSession]) -> None:
    calls: list[str] = []
    async with transaction(sessionmaker, audit_writer=_audit_writer) as tx:
        await tx.session.execute(text("INSERT INTO m1_tx_change VALUES (1)"))
        tx.audit(AuditEvent(action="change.created"))
        tx.after_commit(lambda: calls.append("enqueued"))
        assert calls == []  # not before commit
    assert await _counts(sessionmaker) == (1, 1)
    assert calls == ["enqueued"]


async def test_failed_audit_rolls_back_change(sessionmaker: async_sessionmaker[AsyncSession]) -> None:
    calls: list[str] = []
    with pytest.raises(Exception, match="m1_tx_audit"):
        async with transaction(sessionmaker, audit_writer=_audit_writer) as tx:
            await tx.session.execute(text("INSERT INTO m1_tx_change VALUES (2)"))
            tx.audit(AuditEvent(action="reject"))  # violates the CHECK constraint
            tx.after_commit(lambda: calls.append("enqueued"))
    assert await _counts(sessionmaker) == (0, 0)
    assert calls == []


async def test_audit_without_writer_fails_closed(sessionmaker: async_sessionmaker[AsyncSession]) -> None:
    with pytest.raises(AuditWriterMissingError):
        async with transaction(sessionmaker) as tx:
            await tx.session.execute(text("INSERT INTO m1_tx_change VALUES (3)"))
            tx.audit(AuditEvent(action="change.created"))
    assert await _counts(sessionmaker) == (0, 0)


async def test_exception_in_body_rolls_back(sessionmaker: async_sessionmaker[AsyncSession]) -> None:
    with pytest.raises(ValueError, match="boom"):
        async with transaction(sessionmaker, audit_writer=_audit_writer) as tx:
            await tx.session.execute(text("INSERT INTO m1_tx_change VALUES (4)"))
            tx.audit(AuditEvent(action="change.created"))
            raise ValueError("boom")
    assert await _counts(sessionmaker) == (0, 0)


def test_ryuk_stays_enabled(reaper: int) -> None:
    from testcontainers.core.container import Reaper

    assert os.environ.get("TESTCONTAINERS_RYUK_DISABLED", "").lower() not in {"1", "true", "yes"}
    assert Reaper._instance is not None
    print(f"\nRyuk reaper active; retries used at session start: {reaper}")
