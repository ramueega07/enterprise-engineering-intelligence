"""Async engine and session factory (SQLAlchemy 2.0 + asyncpg, the only M1 driver)."""

from __future__ import annotations

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine


def asyncpg_url(url: str) -> str:
    """Accept `postgresql://` or `postgres://` URLs and select the asyncpg driver."""
    parsed = make_url(url.replace("postgres://", "postgresql://", 1) if url.startswith("postgres://") else url)
    return parsed.set(drivername="postgresql+asyncpg").render_as_string(hide_password=False)


def create_engine(url: str, *, application_name: str = "eeip") -> AsyncEngine:
    return create_async_engine(
        asyncpg_url(url),
        pool_pre_ping=True,
        connect_args={"server_settings": {"application_name": application_name}},
    )


def create_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    # expire_on_commit=False: objects stay usable after commit (e.g. to build the response).
    return async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
