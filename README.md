# EEIP — Enterprise Engineering Intelligence Platform

Status: **M1 (Scaffold)**. Architecture: [docs/INITIAL_ARCHITECTURE.md](docs/INITIAL_ARCHITECTURE.md) (frozen v1.1).
Approved versions and evidence: [docs/TECH_DECISIONS.md](docs/TECH_DECISIONS.md). Decisions: [docs/adr/](docs/adr/).

## Layout

| Path | Contents |
|---|---|
| `apps/web` | Next.js 16 UI (D19: UI only). `src/proxy.ts` does D32-A1 forwarding-header hygiene |
| `packages/api-client` | TypeScript types generated from the FastAPI OpenAPI document, plus `apiFetch` |
| `services/backend` | One Python project (D1): API `eeip.main`, worker `eeip.worker`, Alembic migrations |
| `infrastructure/docker` | Backend (targets `api`, `worker`) and web Dockerfiles; PostgreSQL bootstrap script |
| `infrastructure/ingress` | nginx template for the trusted ingress (D32-A1) |
| `infrastructure/scripts` | `generate_env.py` (local secrets, marker rotation) |
| `tests/security` | Forwarding-layer acceptance tests IP-1 to IP-12 |

## Local stack

Prerequisites: Docker with Compose v2. Python ≥ 3.12 for the helper scripts (stdlib only).

```sh
python infrastructure/scripts/generate_env.py   # creates .env with random secrets (gitignored)
docker compose build
docker compose up -d --wait postgres valkey
docker compose run --rm migrate                 # one-shot: alembic upgrade head + runtime role passwords
docker compose up -d --wait                     # ingress, web, api, worker, postgres, valkey
```

Open <http://127.0.0.1:8080>. Only the ingress publishes a port (127.0.0.1). The API is reached at `/api/v1/...`
through the ingress and Next.js; it is never reachable directly. A browser on the host appears to the API as the
Docker gateway address (expected, architecture §2.7.1).

Useful commands:

```sh
docker compose exec api python -m eeip.cli ping-worker          # Celery round trip
EEIP_DIAGNOSTICS_ENABLED=true docker compose up -d --wait api    # enable /api/v1/_diag/* for the IP tests
python tests/security/ip_acceptance.py                           # IP-1..IP-12 (performs a real marker rotation)
docker compose down -v                                           # stop and delete volumes
```

### Ingress marker rotation

The marker (`EEIP_INGRESS_TOKEN`) is held only by the ingress and Next.js. Next.js accepts the current and the
previous token during a rotation window. Order matters:

1. `python infrastructure/scripts/generate_env.py --rotate-ingress-token` — new current token; old one kept as previous.
2. `docker compose up -d --no-deps --wait web` — Next.js accepts both.
3. `docker compose up -d --no-deps --wait ingress` — the ingress sends the new token.
4. `python infrastructure/scripts/generate_env.py --end-rotation` then `docker compose up -d --no-deps --wait web`.

## Backend development

Tooling is pinned (uv 0.13.10, Python 3.14.10). From `services/backend`:

```sh
uv sync --all-groups
uv run ruff check . && uv run ruff format --check . && uv run pyright
uv run pytest                                   # unit + integration (Docker; PostgreSQL via testcontainers)
EEIP_TEST_PG_BASELINE=minimum uv run pytest     # PostgreSQL 18 / pgvector 0.8.1 minimum baseline
PYTHONPATH=src uv run python -m eeip.cli export-openapi ../../packages/api-client/openapi.json
```

Set `UV_PYTHON_BIN_DIR` (TECH_DECISIONS §5) so uv does not write shims to your user directory. Testcontainers keeps
the Ryuk reaper **enabled**; the session fixture in `tests/conftest.py` implements the approved Docker Desktop
workaround (TECH_DECISIONS §1.6).

## Frontend development

Node.js 26.13.1 and pnpm 12.23.0 (`npm install -g pnpm@12.23.0`; Corepack is not bundled with Node ≥ 25).

```sh
pnpm install --frozen-lockfile                  # dependency build scripts are denied (TECH_DECISIONS §1.5)
pnpm -r run typecheck
pnpm --filter @eeip/web test
pnpm --filter @eeip/api-client generate         # after exporting openapi.json
pnpm --filter @eeip/web build
```

## Rules

- Dependency versions and image digests come only from `docs/TECH_DECISIONS.md`; lockfiles are frozen.
- Secrets live only in `.env` (local) or the secret store; never commit them, never log them.
- The ingress marker is never exposed to browsers, logged, or accepted from an untrusted source.
