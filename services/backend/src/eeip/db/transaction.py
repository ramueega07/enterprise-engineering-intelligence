"""Transaction helper with same-transaction audit writes (D31).

Every state-changing operation runs inside `transaction(...)`. Audit events recorded with `tx.audit(...)` are
written by the configured audit writer **inside the same transaction, immediately before COMMIT**: if the audit
write fails, the whole change rolls back. Side effects that must only happen after a successful commit (for
example enqueueing a job) are registered with `tx.after_commit(...)` and are discarded on rollback.

The audit table and its writer arrive with the audit module (M2); M1 provides the mechanism and its tests.
"""

from __future__ import annotations

import logging
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger("eeip.db.transaction")


@dataclass(frozen=True)
class AuditEvent:
    action: str
    actor_id: uuid.UUID | None = None
    organization_id: uuid.UUID | None = None
    target_type: str | None = None
    target_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


AuditWriter = Callable[[AsyncSession, Sequence[AuditEvent]], Awaitable[None]]
AfterCommit = Callable[[], Awaitable[None] | None]


class AuditWriterMissingError(RuntimeError):
    """Audit events were recorded but no writer is configured — the transaction is rolled back (fail closed)."""


class Transaction:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self._audit_events: list[AuditEvent] = []
        self._after_commit: list[AfterCommit] = []

    def audit(self, event: AuditEvent) -> None:
        self._audit_events.append(event)

    def after_commit(self, callback: AfterCommit) -> None:
        self._after_commit.append(callback)


@asynccontextmanager
async def transaction(
    sessionmaker: async_sessionmaker[AsyncSession], *, audit_writer: AuditWriter | None = None
) -> AsyncIterator[Transaction]:
    async with sessionmaker() as session:
        tx = Transaction(session)
        try:
            async with session.begin():
                yield tx
                if tx._audit_events:
                    if audit_writer is None:
                        raise AuditWriterMissingError(f"{len(tx._audit_events)} audit event(s) without a writer")
                    await audit_writer(session, tuple(tx._audit_events))
                    await session.flush()
            # session.begin() committed here; anything raised above rolled back instead.
        except BaseException:
            tx._after_commit.clear()
            raise
        for callback in tx._after_commit:
            try:
                result = callback()
                if result is not None:
                    await result
            except Exception:
                # The change is committed; a failed post-commit side effect must not be reported as a failed change.
                logger.exception("after_commit callback failed")
