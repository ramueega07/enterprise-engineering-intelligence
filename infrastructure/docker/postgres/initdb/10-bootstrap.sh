#!/usr/bin/env bash
# Privileged bootstrap for LOCAL development and CI only (runs once, as the image superuser, on an empty volume).
# On managed PostgreSQL (Q6) the provider's admin role performs the same three steps.
#   1. eeip_migrator: LOGIN, CREATEROLE, not superuser, no BYPASSRLS — owns the database and all schema objects.
#   2. Database ${EEIP_DB_NAME} owned by eeip_migrator.
#   3. CREATE EXTENSION vector (untrusted: needs a superuser). pg_trgm and citext are trusted and are created by
#      the Alembic base migration as eeip_migrator.
# Runtime roles (eeip_api, eeip_worker) are created by the migration, not here.
set -euo pipefail

: "${EEIP_DB_NAME:?EEIP_DB_NAME is required}"
: "${EEIP_MIGRATOR_DB_PASSWORD:?EEIP_MIGRATOR_DB_PASSWORD is required}"

psql -v ON_ERROR_STOP=1 --no-psqlrc --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v migrator_password="$EEIP_MIGRATOR_DB_PASSWORD" <<'SQL'
CREATE ROLE eeip_migrator LOGIN CREATEROLE NOSUPERUSER NOCREATEDB NOBYPASSRLS NOREPLICATION
  PASSWORD :'migrator_password';
SQL

psql -v ON_ERROR_STOP=1 --no-psqlrc --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v db_name="$EEIP_DB_NAME" <<'SQL'
CREATE DATABASE :"db_name" OWNER eeip_migrator;
SQL

psql -v ON_ERROR_STOP=1 --no-psqlrc --username "$POSTGRES_USER" --dbname "$EEIP_DB_NAME" <<'SQL'
CREATE EXTENSION IF NOT EXISTS vector;
SQL
