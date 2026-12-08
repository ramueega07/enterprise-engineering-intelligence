"""Primary keys are application-generated UUIDv7 (D20). PostgreSQL 18's native `uuidv7()` is not used as the rule."""

from __future__ import annotations

import uuid


def new_id() -> uuid.UUID:
    return uuid.uuid7()
