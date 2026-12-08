"""M1 base: PostgreSQL version guard, extensions, M1 runtime roles (X-9), database CONNECT and schema USAGE.

Runs as `eeip_migrator` (database owner, CREATEROLE, not superuser). Prerequisite, done once by a privileged
bootstrap (local: `infrastructure/docker/postgres/initdb/10-bootstrap.sh`; managed hosting: the provider's admin
role): create `eeip_migrator`, the database owned by it, and the untrusted extension `vector`.

Conventions fixed here for later migrations:
- primary keys are application-generated UUIDv7 (`eeip.db.ids.new_id`, D20);
- constraint names follow `eeip.db.base.NAMING_CONVENTION`;
- application roles get explicit grants only, never `ALTER DEFAULT PRIVILEGES` (PN-1); table privileges
  arrive with each table's migration from M2. Runtime roles have no passwords here; they are set by
  `python -m eeip.cli set-role-passwords`.

Revision ID: 0001_base
Revises:
Create Date: 2026-12-08
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001_base"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

MIN_SERVER_VERSION_NUM = 180000  # P-4: PostgreSQL 18
RUNTIME_ROLES = ("eeip_api", "eeip_worker")  # M1 roles (X-9); others are created in M3/M4
TRUSTED_EXTENSIONS = ("pg_trgm", "citext")


def upgrade() -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
          IF current_setting('server_version_num')::int < {MIN_SERVER_VERSION_NUM} THEN
            RAISE EXCEPTION 'EEIP requires PostgreSQL 18+ (P-4); server is %', current_setting('server_version');
          END IF;
        END $$;
        """
    )
    # `vector` is untrusted: it must already exist (privileged bootstrap). IF NOT EXISTS makes this a no-op then,
    # and fails clearly if the prerequisite is missing.
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    for extension in TRUSTED_EXTENSIONS:
        op.execute(f"CREATE EXTENSION IF NOT EXISTS {extension}")

    for role in RUNTIME_ROLES:
        op.execute(
            f"""
            DO $$
            BEGIN
              IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{role}') THEN
                CREATE ROLE {role} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS NOREPLICATION;
              END IF;
            END $$;
            """
        )
    roles = ", ".join(RUNTIME_ROLES)
    op.execute(
        f"""
        DO $$
        BEGIN
          EXECUTE format('REVOKE ALL ON DATABASE %I FROM PUBLIC', current_database());
          EXECUTE format('GRANT CONNECT ON DATABASE %I TO {roles}', current_database());
        END $$;
        """
    )
    op.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
    op.execute(f"GRANT USAGE ON SCHEMA public TO {roles}")


def downgrade() -> None:
    roles = ", ".join(RUNTIME_ROLES)
    op.execute(f"REVOKE USAGE ON SCHEMA public FROM {roles}")
    op.execute(
        f"""
        DO $$
        BEGIN
          EXECUTE format('REVOKE CONNECT ON DATABASE %I FROM {roles}', current_database());
          EXECUTE format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO PUBLIC', current_database());
        END $$;
        """
    )
    op.execute("GRANT USAGE ON SCHEMA public TO PUBLIC")
    for role in RUNTIME_ROLES:
        op.execute(f"DROP ROLE IF EXISTS {role}")
    for extension in reversed(TRUSTED_EXTENSIONS):
        op.execute(f"DROP EXTENSION IF EXISTS {extension}")
    # `vector` belongs to the privileged bootstrap, not to this migration, so it is left in place.
