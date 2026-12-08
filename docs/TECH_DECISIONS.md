# EEIP — Technology decisions and validation record

| | |
|---|---|
| **Purpose** | Exact versions, compatibility evidence and validation results behind the technology choices in [`INITIAL_ARCHITECTURE.md`](INITIAL_ARCHITECTURE.md) (§9). |
| **Created** | 27 November 2026 |
| **Architecture baseline** | v1.1 — frozen baseline v1.0 plus approved amendment D32-A1 |
| **Status** | P-7 pre-M1 validation **completed**; P-5 and PG-2 **authorized**; P-6 dependency pins **approved** (§1); provisional M1 development and CI pins **approved** (§1.3); excluded and deferred versions recorded (§1.2); pnpm build scripts — **none approved** (§1.5); Tailwind PostCSS integration **approved** (§1.4); testcontainers reaper workaround **approved with conditions** (§1.6). **The M1 dependency baseline is complete.** **P-4 decided (8 Dec 2026): PostgreSQL 18** (§1.7); P-5 retained as the final local baseline and PG-2 revised (§1.1); Q6 hosting **model approved** (managed PostgreSQL), concrete provider and region **deferred** to the shared-deployment stage (§1.7). **M1 not authorized** *(updated 8 Dec 2026: M1 authorized and implemented; results, open items and requested approvals in §6)* |

**Labels.** **Runtime-verified (RT):** a command was run and its output captured. **Documentation-checked (DOC):** compared only with official documentation or package-registry metadata. **Not verified (NV).**

**Evidence location.** All checks ran in throwaway environments outside the project tree: a session scratchpad and disposable Docker containers, all removed afterwards. Scratchpad logs are temporary, so the decisive outputs are reproduced in this file.

**Test environment.** Windows 11 (10.0.26300); Docker Desktop engine 28.1.1; Docker Compose v2.35.1; uv 0.13.10; CPython 3.14.10 (uv-managed on Windows, and `python:3.14.10-slim-trixie` in Linux containers); Node.js 26.13.1 (`node:26.13.1-slim`); pnpm 12.23.0.

---

## 1. Approved dependency pins (P-6 — approved 27 Nov 2026)

| Component | Pinned version | Scope | Key evidence (section 4) |
|---|---|---|---|
| SQLAlchemy | **2.0.58** (with the `asyncio` extra) | Backend | E1, E2 |
| OpenTelemetry SDK | **1.45.2** (`opentelemetry-sdk`; resolves `opentelemetry-api` 1.45.2) | Backend | E2, E3, E4 |
| OpenTelemetry instrumentation | **0.66b2**: `opentelemetry-instrumentation-fastapi`, `-celery`, `-sqlalchemy`, `-httpx` | Backend | E2, E3, E4 |
| HTTPX | **0.28.1** in production **and tests** (resolves `httpcore` 1.0.9) | Backend and tests | E3, E5 |
| TypeScript | **5.9.3** | Frontend | E6 |
| openapi-typescript | **7.13.0** | Frontend (API-client generation) | E6 |
| Valkey | **9.2.1** (broker) | Infrastructure | E7 |

**Conditions attached to the approval:**
- **No HTTPX2**, including as a test-only dependency.
- The Starlette 1.10.0 test-client deprecation warning ("Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.") is **accepted**. The test client works with HTTPX 0.28.1, and HTTPX tracing is verified (E3, E5).
- **SQLAlchemy 2.1** is not used until an OpenTelemetry instrumentation release supports it (section 5).

### 1.1 PostgreSQL versions for local development and CI (P-5 and PG-2 — authorized 26 Nov 2026; revised 8 Dec 2026 after P-4)

**Current (from 8 Dec 2026):**

| Use | Image | Digest | PostgreSQL / pgvector |
|---|---|---|---|
| Local development baseline (P-5 — **final**; retained 8 Dec 2026) | `pgvector/pgvector:0.8.7-pg18` | `sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782` | 18.7 / 0.8.7 |
| CI primary baseline (PG-2) | `pgvector/pgvector:0.8.7-pg18` | `sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782` | 18.7 / 0.8.7 |
| CI minimum managed-extension compatibility baseline (PG-2, revised 8 Dec 2026) | `pgvector/pgvector:0.8.1-pg18` | `sha256:508c5290cda481d4f5f846446a26e9c1b804766828a394a5861de1b348a18b4c` | 18.2 / 0.8.1 |

- The CI minimum baseline covers the oldest pgvector that a managed PostgreSQL 18 offers (E13). It ensures EEIP never relies on pgvector behaviour newer than what a managed host provides.
- **PostgreSQL 16 deployment compatibility is not a requirement** (8 Dec 2026).

**History (preserved):**
- **26 Nov 2026:** P-5 was authorized as "PostgreSQL 18.7 with pgvector 0.8.7, provisional and local-only". PG-2 was authorized as CI compatibility testing against `pgvector/pgvector:0.8.7-pg16` (`sha256:484e838076e04939d27d3e176e91c86eea96236126023be8d3059761122e579f`, PostgreSQL **16.16** / pgvector 0.8.7) as the floor, plus 18.x as the provisional version.
- **8 Dec 2026:** the 16.16 floor was **superseded** by the PostgreSQL 18 / pgvector 0.8.1 baseline above, once P-4 selected PostgreSQL 18 (§1.7).

### 1.2 Tested versions not in the M1 baseline (excluded or deferred)

| Component | Tested version | Status | Reason or milestone |
|---|---|---|---|
| psycopg[binary] | 3.3.9 | **Excluded from M1** | asyncpg is the only M1 database driver |
| mypy | 2.4.1 | **Excluded from M1** | Pyright is the only type checker |
| TanStack Query | 5.108.4 | **Deferred to M2** | Client data fetching begins in M2 |
| PyJWT[crypto] | 2.15.1 | **Deferred to M3** | GitHub App JWT (M3) |
| cryptography | 50.0.2 | **Deferred to M3** | PyJWT dependency |
| argon2-cffi | 25.1.0 | **Deferred to M2** | Password hashing (M2) |

Versions listed here are recorded as tested only; they are **not approved** for M1 lockfiles. They are re-confirmed or replaced when their milestone needs them.

### 1.3 Provisional M1 development and CI pins (approved 27 Nov 2026)

These pins, together with §1 (P-6) and §1.1 (P-5, PG-2), form the **M1 implementation baseline**. They are **provisional M1 development and CI pins, not permanent production technology decisions**, and they do **not** authorize M1. Approved in two steps on 27 Nov 2026: runtimes and frameworks first, then the remaining entries.

| Area | Component | Exact version | Test status | Evidence | Notes and constraints |
|---|---|---|---|---|---|
| Runtime | Python (CPython) | 3.14.10 | RT | E1–E5, E7 | — |
| Runtime | Node.js | 26.13.1 (Active LTS) | RT | E6, E8 | Corepack not bundled; install pnpm with `npm i -g` |
| Backend | FastAPI | 0.165.0 | RT | E1, E5, E8 | — |
| Backend | Starlette | 1.10.0 | RT | E1, E5 | Test client warns about HTTPX; accepted (P-6) |
| Backend | Pydantic | 2.14.4 | RT | E1 | — |
| Backend | asyncpg | 0.32.0 | RT | E1, E2, E9 | **Only M1 database driver** |
| Backend | Alembic | 1.20.1 | RT (install and import only) | — | Migration up/down is first proven by M1's acceptance test |
| Backend | Celery (`celery[redis]`) | 5.7.0 | RT | E4, E7 | — |
| Backend | kombu | 5.7.0 | RT | E4, E7 | Celery dependency |
| Backend | redis-py | 8.2.0 | RT | E7 | Celery broker transport (Valkey 9.2.1) |
| Backend | Uvicorn | 0.54.0 | RT | E1, E8 | `--proxy-headers --forwarded-allow-ips=<Next.js address>` (D32-A1) |
| Backend | httpcore | 1.0.9 | RT | E3, E5 | HTTPX 0.28.1 dependency |
| Python tooling | uv | 0.13.10 | RT | — | Set `UV_PYTHON_BIN_DIR` in developer setup (section 5) |
| Python tooling | Ruff | 0.17.6 | RT | — | Lint and format |
| Python tooling | Pyright | 1.1.414 | RT | — | **Only type checker** |
| Python tooling | pytest | 9.2.0 | RT | — | — |
| Python tooling | pytest-asyncio | 1.5.0 | RT | — | Configure the default fixture loop scope to silence its warning |
| Python tooling | testcontainers | 4.15.0 | RT | E9 | Use `testcontainers.community.postgres`; the `[postgres]` extra adds no driver. Ryuk enabled; Docker Desktop reaper race handled by the approved test-harness workaround (§1.6; E9, E12) |
| Frontend | Next.js | 16.4.6 | RT | E6, E8 | — |
| Frontend | React / React DOM | 19.3.1 | RT | E6, E8, E10 | — |
| Frontend | pnpm | 12.23.0 | RT | E10 | Build scripts denied unless approved individually (§1.5) |
| Frontend | Vitest | 5.1.2 | RT | E10 | Requires Node ^22.12, ^24 or ≥ 26 |
| Frontend | @types/react | 19.2.7 | RT | E6, E10 | — |
| Frontend | @types/node | 24.10.1 (**provisional**) | RT | E6, E10 | Type line 24 differs from the Node 26 runtime; not evaluated further |
| Frontend | Tailwind CSS | 4.3.5 | RT | E10, E11 | Integrated through the PostCSS plugin (§1.4) |
| Frontend | @tailwindcss/postcss | 4.3.5 | RT | E11 | devDependency; approved 27 Nov 2026 (§1.4) |
| Frontend | postcss | 8.5.25 | RT | E11 | devDependency; approved 27 Nov 2026 (§1.4). Next.js 16.4.6 keeps its own internal `postcss` 8.5.23 |
| Image | nginx | `nginx:1.30.8-alpine` @ `sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3` | RT | E8 | D32-A1 ingress |
| Image | Python base | `python:3.14.10-slim-trixie` @ `sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b` | RT | E4, E7, E8 | — |
| Image | Node base | `node:26.13.1-slim` @ `sha256:abe7e5a82b61a8ef67b315b85497c9e65173387ccf2f4a029248184b8e020be5` | RT | E6, E8, E10 | — |

Unchanged: the Valkey 9.2.1 image (P-6, `valkey/valkey:9.2.1` @ `sha256:169567d6288e5f08aa141847c0c3e0864a32e727682ca6f052a20567c7103ef8`) and the PostgreSQL images (§1.1). OpenTelemetry API 1.45.2 is covered by the P-6 SDK pin.

**Rules for the M1 baseline (approved 27 Nov 2026):**
- Lockfiles (`uv.lock`, `pnpm-lock.yaml`) preserve these **exact** versions; images are referenced by tag **and** digest.
- **No automatic dependency upgrades during M1**: no unpinned ranges for direct dependencies, no automated update bots merging changes, and no lockfile refresh without an approval.
- **No arbitrary age-based cooldown** is applied to tested versions.
- pnpm dependency build scripts are **denied by default**; **none is approved** (§1.5). Any other build script needs a separate approval.
- **`requires-python = "==3.14.10"`** (approved 27 Nov 2026): an intentional exact patch-level restriction for the M1 baseline.
- Testcontainers keeps the **Ryuk reaper enabled**; `TESTCONTAINERS_RYUK_DISABLED=true` is **not** set (§1.6).
- Tailwind is integrated **only** through `@tailwindcss/postcss`; `@tailwindcss/cli` is **not** added (§1.4).

### 1.4 Tailwind integration — PostCSS plugin (approved 27 Nov 2026)

**Decision:**
- **Pins:** Tailwind CSS 4.3.5 (retained), integrated through its PostCSS plugin. **`@tailwindcss/postcss` 4.3.5** and **`postcss` 8.5.25** are approved as M1 devDependencies.
- **Configuration (verified in E11):** `postcss.config.mjs` with `plugins: { "@tailwindcss/postcss": {} }`, and `@import "tailwindcss";` in the global stylesheet imported by the root layout.
- **`@tailwindcss/cli` is not added**: the PostCSS route works, so the CLI is unnecessary.

Validation evidence: **E11** (section 4).

| Item | Finding | Label |
|---|---|---|
| Package | `@tailwindcss/postcss` 4.3.5 (published 2026-11-06, MIT). Dependencies: `tailwindcss` **exactly 4.3.5**, `@tailwindcss/node` 4.3.5, `@tailwindcss/oxide` 4.3.5, `postcss ^8.5.25`, `@alloc/quick-lru ^5.2.0`. No install scripts; no `@parcel/watcher` | DOC |
| Documented integration | Tailwind's Next.js guide installs `tailwindcss @tailwindcss/postcss postcss` and configures `postcss.config.mjs`. `postcss` is therefore a direct dependency and is pinned (8.5.25, the lowest version satisfying `^8.5.25`) | DOC |
| Install with pnpm 12.23.0 | No dependency build scripts flagged; no `allowBuilds` entry needed for this integration | RT (E11) |
| Production build (Next.js 16.4.6, TypeScript 5.9.3, Node.js 26.13.1) | Compiled, type-checked, statically generated | RT (E11) |
| Generated CSS | Contains `p-7`, `text-emerald-700` and the responsive `md:grid-cols-3` rule (`@media`, `grid-template-columns:repeat(3,minmax(0,1fr))`) | RT (E11) |
| Served by `next start` | The page links the CSS chunk; the served stylesheet (4,455 bytes) contains the utilities | RT (E11) |
| Two `postcss` versions | `next@16.4.6` pins its internal `postcss` to exactly 8.5.23; `@tailwindcss/postcss` requires `^8.5.25`. Both coexist; the build is unaffected. Cannot be deduplicated without changing Next.js | RT (E11) |
| `@tailwindcss/cli` 4.3.5 (earlier candidate) | One-off build verified (E10); watch mode inconclusive inside a container. Not needed; **not added** | RT + inconclusive |

### 1.5 pnpm dependency build scripts — decision: none approved (27 Nov 2026)

**Decision:**
- **No dependency build script is approved.**
- `@parcel/watcher@2.6.0` stays **explicitly denied** with `allowBuilds: { "@parcel/watcher": false }`.
- Any other dependency build script needs a separate approval.
- With the recommended PostCSS integration (§1.4), no package in the M1 frontend set has a build script at all (E11). The explicit denial of `@parcel/watcher` is kept as a guard.

**Evidence behind the decision:**

With the approved frontend set installed by pnpm 12.23.0 (Next.js 16.4.6, React 19.3.1, TypeScript 5.9.3, openapi-typescript 7.13.0, Vitest 5.1.2, @types/react 19.2.7, @types/node 24.10.1, Tailwind CSS 4.3.5 and the candidate `@tailwindcss/cli` 4.3.5), pnpm reported **exactly one** dependency with a build script (E10):

| Package | Script | What it does | Needed? |
|---|---|---|---|
| `@parcel/watcher@2.6.0` (dependency of `@tailwindcss/cli`) | `install: node scripts/build-from-source.js` | Compiles the native module from source **only** when `npm_config_build_from_source=true`; otherwise it does nothing. The prebuilt binary `@parcel/watcher-linux-x64-glibc@2.6.0` is installed as an optional dependency and loads correctly | **No.** With the script explicitly denied, install succeeds and the Tailwind CLI build, Next.js build and type check, Vitest and openapi-typescript all pass |

No other package in the set requires a build script; Next.js, React, TypeScript, Vitest and openapi-typescript need none.

### 1.6 Testcontainers reaper (Ryuk) — workaround approved with conditions (27 Nov 2026)

**Decision:** the narrowly scoped test-harness workaround below is **approved** for M1, subject to these conditions:

1. **Ryuk stays enabled.** `TESTCONTAINERS_RYUK_DISABLED=true` is never set.
2. **At most five retries**, with the documented back-off (0.5 s × attempt number).
3. **Only the current process's own half-created reaper may be deleted**, located by its **exact** name `testcontainers-ryuk-<SESSION_ID>`, where `SESSION_ID` is the current process's testcontainers session ID.
   - Use a direct lookup of that full name, for example `docker.from_env().containers.get(name)`.
   - Never use list filters or partial or pattern matching on container names. Docker's `name` filter matches substrings.
   - Never remove another process's reaper or any other container.
4. **Normal Ryuk cleanup** of PostgreSQL test containers is preserved.
5. **If all retries fail, the test session fails** with a clear error naming the reaper and the last exception.
6. **The workaround depends on testcontainers internals** (`testcontainers.core.container.Reaper`, `Reaper.get_instance`, `Reaper.delete_instance`, `testcontainers.core.labels.SESSION_ID`) and must be **revalidated after every testcontainers version change**: the race, recovery, and abrupt-kill cleanup tests of E12.
7. **During M1** it must be validated on the **actual CI runner** as well as on local Docker Desktop. Results are recorded here.

Validation evidence: **E9, E12** (section 4) and the runs below.

**Root cause** (testcontainers 4.15.0 source, `core/container.py` `Reaper._create_instance` and `core/docker_client.py` `port`):
1. The reaper (`testcontainers/ryuk:0.8.1`) is created **once per process**, on the first container start.
2. After its "Started!" log line, testcontainers reads the published port **once, without retry**.
3. On Docker Desktop for Windows the mapping is occasionally not yet published, which raises `ConnectionError: Port mapping for container … and port 8080 is not available`.
4. The half-created reaper keeps its session-scoped name (`testcontainers-ryuk-<SESSION_ID>`), so every later container start in the same process then fails with **409 Conflict**: one race poisons the whole test session.

**Does serial execution avoid it?** No. It lowers the rate but does not eliminate it (E12):

| Run | Setup (Ryuk enabled throughout) | Result |
|---|---|---|
| E9 | 6 separate processes, back-to-back | 3/6 passed |
| R1 | 10 separate processes, back-to-back | 9/10 passed; the failure was the **first** run, with no other reaper running |
| R2 | 15 separate processes, strictly serial, each waiting until no reaper is running | 15/15 passed |
| R3 | 5 processes × 10 container cycles (one reaper per process, like one pytest session), serial with waiting | 4 sessions 40/40; **1 session lost the race on its first start, then 9 × 409 Conflict** |

A reaper disappears about 1 s after its process exits. Cleanup was reliable in every run: no leftover PostgreSQL or reaper containers.

**Approved workaround.** It applies only to the test harness, keeps Ryuk enabled, and sets no global variable. A session-start fixture, run before any container, does the following:
1. Call `Reaper.get_instance()`.
2. On `ConnectionError`, call `Reaper.delete_instance()` (stops the half-created reaper, which is auto-removed). Then force-remove the container with the exact name `testcontainers-ryuk-<SESSION_ID>` of the current process, if it still exists, using a direct full-name lookup.
3. Retry up to 5 times with a 0.5 s × attempt back-off; fail the session clearly if all attempts fail.

| Run | Setup | Result |
|---|---|---|
| R4 | 25 separate processes, back-to-back (worst case, no waiting), 2 cycles each, with the workaround | **50/50 container cycles passed**; the race occurred in 1/25 sessions and was recovered on the first retry; no leftovers |
| Abrupt kill (`kill -9` mid-test) | Without workaround: 1 run. With workaround: 2 runs | The reaper removed the orphaned PostgreSQL container about 12 s after the kill in all 3 runs (reconnection timeout 10 s) |

**Cleanup implications:**
- The reaper remains active for the whole session, so containers of crashed or killed test processes are still removed.
- The only extra deletion is of the session's own half-created reaper, identified by its unique session name.
- No other container is touched.
- The workaround uses testcontainers internals (`Reaper`, `SESSION_ID`), so it must be revalidated after every testcontainers version change (condition 6).

**Rejected alternative:** disabling Ryuk (`TESTCONTAINERS_RYUK_DISABLED=true`) passed 6/6 (E9) but loses cleanup of killed test processes.

**Open validation in M1:** the workaround on the CI runner and on local Docker Desktop (condition 7). The scratchpad prototype used for R4 and the abrupt-kill runs is evidence only; the M1 fixture is written and validated in M1.

### 1.7 P-4 final PostgreSQL major version and Q6 hosting model (approved 8 Dec 2026)

**Decisions (approved 8 Dec 2026):**

| ID | Decision |
|---|---|
| **P-4** | **PostgreSQL 18** is EEIP's final PostgreSQL major version |
| **P-5** | PostgreSQL 18.7 with pgvector 0.8.7 is retained as the **final local development baseline** (§1.1) |
| **PG-2** | The CI compatibility floor PostgreSQL 16.16 is **replaced** by PostgreSQL 18 with pgvector **0.8.1** as the minimum managed-extension compatibility baseline; PostgreSQL 18.7 with pgvector 0.8.7 stays the **primary CI baseline**; PostgreSQL 16 deployment compatibility is **not** a requirement (§1.1) |
| **Q6** | **Hosting model approved:** managed PostgreSQL. **Deferred:** the concrete cloud provider and region, until the shared-deployment stage (existing Q6 deadline: before any shared, staging or production deployment; M12 at the latest) |

**Hosting compatibility constraint (binding on the Q6 provider selection):** the chosen managed PostgreSQL service must offer **PostgreSQL 18** with **pgvector ≥ 0.8.1**, plus `pg_trgm` and `citext`. Before shared deployment it must also pass the provider checks in `INITIAL_ARCHITECTURE.md` §9.7:
- role creation with `GRANT … WITH INHERIT FALSE, SET TRUE` from the provider's admin role;
- pooler behaviour;
- parameter control;
- `session_replication_role` protection;
- restore preserving roles, grants, policies and triggers (§5.9).

**Justification (OD-1 criteria, recorded in `INITIAL_ARCHITECTURE.md` §9):**

| Criterion | PostgreSQL 16 | 17 | **18** | 19 |
|---|---|---|---|---|
| ≥ 16 (D38 C1) | ✓ | ✓ | ✓ | ✓ |
| pgvector HNSW, half-precision, iterative scans | ✓ (§3) | ✓ (§3) | ✓ with pgvector 0.8.1, 0.8.2, 0.8.6 and 0.8.7 (E13, §3) | ✓ (§3) |
| At least one minor release | ✓ | ✓ | ✓ (18.7) | ✗ (19.0 only) |
| Offered by managed providers (E13) | ✓ | ✓ | ✓: AWS RDS, AWS Aurora, Azure Flexible Server, Neon, Crunchy Bridge; Google Cloud SQL per search-indexed release notes | preview on AWS RDS and Azure |
| Community support ends (postgresql.org, checked 26 Nov 2026) | 9 Nov 2028 | 8 Nov 2029 | **14 Nov 2030** | 19 Nov 2031 |
| Validated locally | CI floor only (P-7) | P-7 only | P-5 baseline, P-7, E13 | rejected in P-7 |

Further reasons:
- PostgreSQL 18 has the longest support window of the versions that meet every criterion.
- It is the line already validated end to end locally.
- Its current minor (18.7) matches the latest RDS and Crunchy Bridge offerings.
- Native `uuidv7()` is available as an optional database default (D20 keeps application-generated UUIDv7 as the rule).

**Alternatives rejected:**
- **16:** support ends Nov 2028, which would force a major upgrade soon after the MVP.
- **17:** valid, but support ends a year earlier than 18, and it is not the validated local line.
- **19:** no minor release yet; preview on AWS RDS and Azure.
- **Self-hosted PostgreSQL** as the hosting model: allows exact pgvector versions and superuser access, but makes backups, PITR, upgrades and on-call EEIP's responsibility, too much for the planned one-developer operation (architecture assumption 6). It remains a fallback, not the plan.

**Operational and migration implications:**
- Migrations may use PostgreSQL 18 features from M1. Any PostgreSQL-18-only feature must still be a deliberate choice, recorded in the migration or ADR.
- Managed providers assign the pgvector version per minor release, so it cannot be pinned. CI's pgvector 0.8.1 baseline guards against relying on newer behaviour; repeat the E13 checks after every managed minor upgrade.
- Future major upgrades (19 or later) use the provider's in-place major-version upgrade. Before running one, verify pgvector availability on the target version and run the §5.9 restore-and-roles test.

**Remaining dependencies (unchanged deadlines):**
- the concrete provider and region (Q6) and the §9.7 provider checks, before shared deployment;
- the operator-credential broker (W-12r), backup/DR (§5.9) and break-glass (§5.10), before shared deployment;
- Google Cloud SQL and Supabase details are not verified at page level and must be re-checked only if they are shortlisted (E13).

---

## 2. Dependency specification

No dependency manifests exist yet: `pyproject.toml`, `uv.lock`, `package.json`, `pnpm-lock.yaml` and `docker-compose.yml` are created in M1, which is not authorized. When M1 creates them, they must contain these approved pins verbatim.

**Python (`pyproject.toml`, backend):**

```toml
requires-python = "==3.14.10"           # §1.3
dependencies = [
  "fastapi==0.165.0",                   # §1.3
  "starlette==1.10.0",                  # §1.3
  "pydantic==2.14.4",                   # §1.3
  "sqlalchemy[asyncio]==2.0.58",        # P-6
  "asyncpg==0.32.0",                    # §1.3 — only database driver (no psycopg)
  "alembic==1.20.1",                    # §1.3
  "celery[redis]==5.7.0",               # §1.3
  "kombu==5.7.0",                       # §1.3 (Celery dependency, locked explicitly)
  "redis==8.2.0",                       # §1.3
  "uvicorn==0.54.0",                    # §1.3
  "httpx==0.28.1",                      # P-6 — production and tests; no httpx2
  "httpcore==1.0.9",                    # §1.3 (HTTPX dependency, locked explicitly)
  "opentelemetry-sdk==1.45.2",          # P-6
  "opentelemetry-instrumentation-fastapi==0.66b2",
  "opentelemetry-instrumentation-celery==0.66b2",
  "opentelemetry-instrumentation-sqlalchemy==0.66b2",
  "opentelemetry-instrumentation-httpx==0.66b2",
]

[dependency-groups]
dev = [
  "ruff==0.17.6", "pyright==1.1.414",   # Pyright is the only type checker (no mypy)
  "pytest==9.2.0", "pytest-asyncio==1.5.0",
  "testcontainers==4.15.0",             # import testcontainers.community.postgres
]
# Tooling: uv 0.13.10. Deferred, not in M1: PyJWT, cryptography (M3), argon2-cffi (M2), psycopg (excluded)
```

**Frontend (`package.json`, web):**

```json
"engines": { "node": "26.13.1" },
"packageManager": "pnpm@12.23.0",
"dependencies": { "next": "16.4.6", "react": "19.3.1", "react-dom": "19.3.1" },
"devDependencies": {
  "typescript": "5.9.3", "openapi-typescript": "7.13.0", "vitest": "5.1.2",
  "@types/react": "19.2.7", "@types/node": "24.10.1",
  "tailwindcss": "4.3.5", "@tailwindcss/postcss": "4.3.5", "postcss": "8.5.25"
}
```

**Tailwind configuration (§1.4, verified in E11):**

```js
// postcss.config.mjs
const config = { plugins: { "@tailwindcss/postcss": {} } };
export default config;
```

```css
/* global stylesheet imported by the root layout (e.g. app/globals.css) */
@import "tailwindcss";
```

**pnpm build-script policy (`pnpm-workspace.yaml`; approved 27 Nov 2026, §1.5):**

```yaml
allowBuilds:
  "@parcel/watcher": false   # explicitly denied; no dependency build script is approved
```

Not included: `@tailwindcss/cli` (not needed, §1.4) and TanStack Query (deferred to M2).

**Testcontainers (§1.6):** Ryuk enabled; no `TESTCONTAINERS_RYUK_DISABLED`; the approved session-start reaper fixture, subject to the conditions in §1.6.

**Images (Compose / CI), by tag and digest:**
- Ingress: `nginx:1.30.8-alpine` @ `sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3`.
- Backend base: `python:3.14.10-slim-trixie` @ `sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b`.
- Web base: `node:26.13.1-slim` @ `sha256:abe7e5a82b61a8ef67b315b85497c9e65173387ccf2f4a029248184b8e020be5`.
- Broker: `valkey/valkey:9.2.1` @ `sha256:169567d6288e5f08aa141847c0c3e0864a32e727682ca6f052a20567c7103ef8`.
- Secret scanner (approved 8 Dec 2026, §6.7): `ghcr.io/gitleaks/gitleaks:v8.30.1` @ `sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f` (CI only).
- PostgreSQL (§1.1, revised 8 Dec 2026): `pgvector/pgvector:0.8.7-pg18` @ `sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782` (local and CI primary) and `pgvector/pgvector:0.8.1-pg18` @ `sha256:508c5290cda481d4f5f846446a26e9c1b804766828a394a5861de1b348a18b4c` (CI minimum managed-extension baseline). The former 16.16 floor image is no longer used.

---

## 3. P-7 pre-M1 validation summary (§9.1)

Run 26 Nov 2026; follow-up checks 27 Nov 2026.

| §9.1 area | Result | Label |
|---|---|---|
| Runtimes | CPython 3.14.10 and Node.js 26.13.1 work. Python status: 3.14 bugfix (to 2030-10), 3.15 bugfix but Celery, Uvicorn and OpenTelemetry classify only up to 3.14. Node 26 Active LTS (to 2029-04-30) | RT + DOC |
| Python tooling | uv lock/sync/`lock --check`; optional `local-embeddings` group excluded by default and included on request; Ruff, mypy, Pyright, pytest, pytest-asyncio and testcontainers run. testcontainers' first cold run failed while pulling its helper image, then passed 3 of 3 | RT |
| Backend libraries | Smoke suite 10/10 (E1) | RT |
| PostgreSQL candidates 16.16 / 17.12 / 18.7 / 19.0 | All: `vector` 0.8.7, `pg_trgm` 1.6; `citext` **1.6 on 16 and 17, 1.8 on 18 and 19** (corrected 8 Dec 2026 from the original P-7 logs; this row originally said "`citext` 1.6" for all four); HNSW on `vector` and `halfvec`; iterative scans turn 0/10 into 10/10 filtered results; `GRANT … WITH INHERIT FALSE, SET TRUE`. Native `uuidv7()` only on 18 and 19. 19.0 has no minor release yet and pgvector's released changelog does not mention it | RT + DOC |
| Redis vs Valkey | Identical results for Valkey 9.2.1 and Redis 8.12.0 (E7). Licences: Valkey BSD-3-Clause; Redis 8+ RSALv2 / SSPLv1 / AGPLv3 | RT + DOC |
| Frontend | Next.js 16.4.6 production build; `/api` rewrite forwards cookies, CSRF header and POST; rewrite responses not cached; SSE incremental. Next.js passes forwarding headers verbatim and cannot see the client address, which led to D32-A1 (E8). Vitest, Tailwind CLI and TypeScript run | RT |
| Observability | OpenTelemetry spans without a collector for FastAPI, HTTPX and Celery (producer and consumer); SQLAlchemy spans only with SQLAlchemy 2.0.x (E2) | RT |
| Infrastructure | Docker engine 28.1.1, Compose v2.35.1. GitHub-hosted `ubuntu-latest` is Ubuntu 26.04; `ubuntu-24.04` is still available | RT + DOC |

**Not verified in P-7:**
- Alembic migrations up/down (no migration scripts written);
- Playwright browsers;
- the shadcn/ui CLI (documentation lists Tailwind v4 and React 19 support);
- Next.js server-side data-cache defaults;
- managed-provider availability (Q6) — addressed on 27 Nov 2026 by E13 (documentation checks); provider-level runtime checks remain under Q6.

**Observation for M2 (§9.2):** on a reused session, after a transaction that used `set_config('app.org_id', …, true)` ends, `current_setting('app.org_id', true)` returns `''` rather than `NULL`. A policy that casts it straight to `uuid` would raise an error instead of returning zero rows: still fail-closed, but the policy expression must handle it.

---

## 4. Compatibility evidence for the approved set

The tested set is the approved pins of section 1 together with the versions in 1.2, on CPython 3.14.10. It was run on 27 Nov 2026 against `pgvector/pgvector:0.8.7-pg18` (PostgreSQL 18.7).

**E1 — Backend smoke suite: 10/10 passed.**
- stdlib `uuid.uuid7()` (version 7, monotonic, unique ×2000; D20);
- PyJWT RS256 App-JWT shape;
- HTTPX does not follow redirects by default (`301` returned; W-15r);
- argon2-cffi defaults to Argon2id;
- Uvicorn `ProxyHeadersMiddleware`: a trusted peer yields the right-most untrusted `X-Forwarded-For`, and headers from an untrusted peer are ignored;
- FastAPI app with OpenTelemetry spans without a collector;
- SQLAlchemy 2.0.58 async with **asyncpg 0.32.0 and psycopg 3.3.9**: connects to 18.7, `set_config(…, true)` is transaction-local, and an `after_commit` hook on `AsyncSession.sync_session` fires on commit only.

**E2 — SQLAlchemy tracing.** `opentelemetry-instrumentation-sqlalchemy` 0.66b2 with SQLAlchemy 2.0.58 produced `connect` and `SELECT` spans for asyncpg and psycopg 3. With SQLAlchemy 2.1.9 it produced **no spans**: the package declares `sqlalchemy >= 1.0.0, < 2.1.0`, and `get_dependency_conflicts` reports that nothing can be instrumented.

**E3 — HTTPX tracing.** Against a real local HTTP server, `opentelemetry-instrumentation-httpx` 0.66b2 produced a `GET` span (status 301, no redirect followed) for HTTPX 0.28.1, and also for 0.29.0. A first check that used `MockTransport` showed no spans for any client; it was invalid, because the mock bypasses the instrumented transport, and was replaced by the real-socket test.

**E4 — Celery tracing.** Celery 5.7.0 prefork worker on Linux with `opentelemetry-instrumentation-celery` 0.66b2: a PRODUCER span `apply_async/…` and a CONSUMER span `run/…`.

**E5 — Test client with HTTPX 0.28.1 and no HTTPX2.** `fastapi.testclient.TestClient` GET returned 200; the client module was `httpx`; one deprecation warning was emitted and is accepted under P-6.

**E6 — TypeScript 5.9.3 on Node.js 26.13.1.**
- Next.js 16.4.6 TypeScript project build: compiled and type-checked.
- `openapi-typescript` 7.13.0 generated types from FastAPI's OpenAPI 3.1 document, and `tsc --strict` checked them with no errors.
- 5.9.3 is the only line inside `openapi-typescript`'s declared peer range (`typescript ^5.x`).
- Comparison: TypeScript 6.0.3 works but is outside that range. TypeScript 7.0.2 breaks `openapi-typescript` (`ts.factory` is undefined). Next.js builds with all three.

**E7 — Valkey 9.2.1 broker (Celery 5.7.0, redis-py 8.2.0; plain and TLS): 14/14 passed.**
- unauthenticated connections are rejected;
- the ACL user authenticates, both plain and over TLS with CA verification;
- TLS without a trusted CA is refused;
- Celery prefork round trip with `acks_late`, `task_reject_on_worker_lost` and prefetch 1;
- an `ignore_result` job-style task runs.

Python ≥ 3.13 verifies X.509 strictly by default, so broker certificates must carry Authority and Subject Key Identifiers.

**E8 — D32-A1 trusted ingress.** Topology: nginx 1.30.8-alpine, then Next.js 16.4.6 production build, then a FastAPI stub under Uvicorn 0.54.0, on `edge`/`app`/`internal` networks. The marker was a 256-bit random value injected through nginx's environment template and Next.js's environment. Results (tests IP-1 to IP-9, IP-11, IP-12 in architecture §2.7.1):

| Test | Result |
|---|---|
| Client 10.201.0.50 through the ingress | Resolved `10.201.0.50` |
| Spoofed `X-Forwarded-For` / `X-Real-IP` / `Forwarded` | Resolved `10.201.0.50`; no spoofed value at the API |
| Spoofed headers plus a forged marker; plus an empty marker | Resolved `10.201.0.50`; the marker never reached the API |
| Marker in any response to the client | Never present |
| Client to Next.js or the API directly (name, IP); host to API or Next.js ports | Unreachable |
| App-network workload to the API | Unreachable |
| App-network workload to Next.js with spoofed `X-Forwarded-For`, no marker / wrong 64-character marker | Resolved the Next.js address `10.203.0.10`, never the injected value |
| Internal-network workload to the API with spoofed headers | Ignored; resolved its own address |
| Marker value in nginx, Next.js and API logs | 0 occurrences |
| Next.js started with a 16-byte token | Fail closed: forwarding header dropped |
| SSE through ingress → Next.js → API | Events at 0.18 / 1.18 / 2.19 / 3.19 / 4.19 s; `private, no-store, no-transform` kept |
| Cookies and CSRF header | Forwarded |
| Host browser through the published port (local development) | Docker gateway address (expected) |

Not yet run: marker rotation (IP-10, in M1) and audit and rate-limit use of the resolved IP (IP-13, from M2).

**E9 — testcontainers 4.15.0 with asyncpg 0.32.0 as the only driver (27 Nov 2026, Windows, Docker Desktop).**
- `testcontainers.community.postgres.PostgresContainer("pgvector/pgvector:0.8.7-pg18@sha256:38681dc6…", driver=None)` gives a `postgresql://` URL.
- asyncpg connected to PostgreSQL 18.7 with `vector` 0.8.7 available, and the community module raised no deprecation warning. The `[postgres]` extra declares no requirements, so no psycopg is pulled in.
- **With the default reaper (Ryuk 0.8.1): 3 of 6 back-to-back runs passed.** The others failed with `ConnectionError: Port mapping for container … and port 8080 is not available` while earlier reaper containers were still running.
- **With `TESTCONTAINERS_RYUK_DISABLED=true`: 6 of 6 passed**, and the context manager removed every test container.

**E10 — pnpm build scripts and Tailwind CLI (27 Nov 2026).** Run on `node:26.13.1-slim` @ `sha256:abe7e5a8…` with pnpm 12.23.0 and the approved frontend set plus the candidate `@tailwindcss/cli` 4.3.5.
- **Default install:** `ERR_PNPM_IGNORED_BUILDS`, "Ignored build scripts: @parcel/watcher@2.6.0", the only package listed by `pnpm ignored-builds`.
- **The script:** `install: node scripts/build-from-source.js` compiles only when `npm_config_build_from_source=true`. When it was allowed, it ran and produced no build output.
- **With `allowBuilds: { "@parcel/watcher": false }`:** install succeeded. All of these passed:
  - Next.js 16.4.6 build with TypeScript 5.9.3 type check;
  - Vitest 5.1.2;
  - `openapi-typescript` 7.13.0 generation;
  - the Tailwind CLI one-off build;
  - the prebuilt `@parcel/watcher-linux-x64-glibc@2.6.0` loaded through its real dependency path.
- **Tailwind `--watch`** did not rebuild on changes inside the container, with the script allowed or denied: inconclusive.

**E11 — Tailwind PostCSS integration (27 Nov 2026).** Run on `node:26.13.1-slim` @ `sha256:abe7e5a8…` with pnpm 12.23.0.
- **Packages:** `next` 16.4.6, `react`/`react-dom` 19.3.1, `typescript` 5.9.3, `@types/react` 19.2.7, `@types/node` 24.10.1, `tailwindcss` 4.3.5, `@tailwindcss/postcss` 4.3.5, `postcss` 8.5.25.
- **Configuration:** `postcss.config.mjs` with `plugins: { "@tailwindcss/postcss": {} }`, and `@import "tailwindcss";` in `app/globals.css` imported by the root layout.
- **Install:** completed with exit code 0 and **no** ignored build scripts; no `allowBuilds` entry was set.
- **Resolved:** `@tailwindcss/node` and `@tailwindcss/oxide` 4.3.5; `postcss` 8.5.25 (for the plugin) and 8.5.23 (pinned by `next@16.4.6`, confirmed with `pnpm why postcss`).
- **`next build`:** "✓ Compiled successfully", "Finished TypeScript", static pages generated (3/3).
- **Built CSS** (`.next/static/chunks/*.css`) contains `.p-7`, `text-emerald-700` and `md\:grid-cols-3` with `grid-template-columns:repeat(3,minmax(0,1fr))`.
- **`next start`:** `/` links `/_next/static/chunks/38v9ni-30guw9.css`; the served stylesheet (4,455 bytes) contains `text-emerald-700`.

**E12 — Testcontainers reaper investigation (27 Nov 2026; Windows host, Docker Desktop 28.1.1, testcontainers 4.15.0, Ryuk 0.8.1 enabled, asyncpg 0.32.0, `pgvector/pgvector:0.8.7-pg18` by digest).** Run results R1–R4 and the abrupt-kill results are in §1.6.
- **Failure signatures:** `ConnectionError: Port mapping for container … and port 8080 is not available` on the session's first container start, after 0.5–0.6 s; and, after a lost race, `APIError: 409 Client Error … containers/create?name=testcontainers-ryuk-<SESSION_ID>` on every later start in the same process.
- **Leftovers:** after all runs, 0 PostgreSQL and 0 reaper containers.

**E13 — PostgreSQL 18 hosting compatibility (evidence for P-4; verified 27 Nov 2026; decision approved 8 Dec 2026).**

*Part A — managed-provider documentation (DOC; providers' own pages read 27 Nov 2026 unless marked otherwise):*

| Provider | PostgreSQL 18 | Latest 18 minor | pgvector on 18 | `pg_trgm` / `citext` on 18 | Source (official unless marked) |
|---|---|---|---|---|---|
| AWS RDS for PostgreSQL | Available (19.0 is preview only) | 18.7 | 0.8.6 on 18.7; 0.8.2 on 18.4–18.6; 0.8.1 on 18.3; 0.8.0 only on 18.0 preview, RC and beta builds | 1.6 / 1.8 | docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-extensions.html; …/postgresql-versions.html |
| AWS Aurora PostgreSQL | Available | 18.6 | 0.8.2 on 18.4 and 18.6; 0.8.1 on 18.3 | 1.6 / 1.6 | docs.aws.amazon.com/AmazonRDS/latest/AuroraPostgreSQLReleaseNotes/AuroraPostgreSQL.Extensions.html |
| Azure Database for PostgreSQL Flexible Server | Available (19 preview, East Asia only) | 18.6 | 0.8.7 | 1.6 / 1.8 | learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-supported-versions; …/extensions/concepts-extensions-by-engine (partly readable); release notes. Extensions must be allow-listed before installation (release notes) |
| Neon | Available; default for new projects | not stated | 0.8.7 | 1.6 / 1.8 | neon.com/docs/reference/compatibility; neon.com/docs/extensions/pg-extensions |
| Crunchy Bridge | Available (since 7 Nov 2025) | 18.7 (changelog, 12 Nov 2026) | not stated | listed, no versions | docs.crunchybridge.com/concepts/postgres-versions; docs.crunchybridge.com/changelog |
| Google Cloud SQL for PostgreSQL | Generally available since 20 Nov 2025 | not confirmed | 0.8.5 (release-note entry dated 27 Aug 2026) | not confirmed | **Search-indexed release notes only** (docs.cloud.google.com/sql/docs/postgres/release-notes). Reading the page was denied by tool permissions, so this is not verified at page level |
| Supabase | not confirmed | — | not stated | not stated | supabase.com docs and changelog (no PostgreSQL 18 statement found) |

Community end-of-support dates (postgresql.org versioning page, checked 26 Nov 2026): 16 → 9 Nov 2028; 17 → 8 Nov 2029; 18 → 14 Nov 2030; 19 → 19 Nov 2031.

*Part B — PostgreSQL 18 with the older pgvector releases that managed services ship (RT; 27 Nov 2026; same SQL spike as P-7, §3).* No `pgvector/pgvector:0.8.0-pg18` image exists (Docker Hub returns 404): pgvector 0.8.1 is the first release supporting PostgreSQL 18.

| Image (digest from Docker Hub, matching the local pull) | Server | Extensions | HNSW `vector` / `halfvec` plans | Iterative scans (selective filter, LIMIT 10): off / relaxed / strict | `uuidv7()` | `INHERIT FALSE, SET TRUE` | Errors |
|---|---|---|---|---|---|---|---|
| `pgvector/pgvector:0.8.1-pg18` @ `sha256:508c5290cda481d4f5f846446a26e9c1b804766828a394a5861de1b348a18b4c` | 18.2 | vector 0.8.1, pg_trgm 1.6, citext 1.8 | ✓ / ✓ | 0 / 10 / 10 | ✓ | ✓ | 0 |
| `pgvector/pgvector:0.8.2-pg18` @ `sha256:42e7f6b4e1eceb02ff14e3e6bc6108bbe259abbe83879dc1845d0da1ddeb555d` | 18.4 | vector 0.8.2, pg_trgm 1.6, citext 1.8 | ✓ / ✓ | 0 / 10 / 10 | ✓ | ✓ | 0 |
| `pgvector/pgvector:0.8.6-pg18` @ `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` | 18.6 | vector 0.8.6, pg_trgm 1.6, citext 1.8 | ✓ / ✓ | 0 / 10 / 10 | ✓ | ✓ | 0 |
| `pgvector/pgvector:0.8.7-pg18` @ `sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782` (P-7) | 18.7 | vector 0.8.7, pg_trgm 1.6, citext 1.8 | ✓ / ✓ | 0 / 10 / 10 | ✓ | ✓ | 0 |

*Not verified (needed only before shared deployment, with the Q6 provider):*
- provider admin-role ability to create EEIP roles with `INHERIT FALSE, SET TRUE`;
- managed pooler behaviour;
- parameter control;
- `session_replication_role` protection;
- restore preserving roles, grants, policies and triggers;
- Valkey or Redis offerings and their ACL and TLS behaviour.

---

## 5. Known compatibility constraints and re-evaluation triggers

| Constraint | Effect | Re-evaluate when |
|---|---|---|
| OpenTelemetry SQLAlchemy instrumentation 0.66b2 supports `< 2.1.0` | SQLAlchemy stays on 2.0.x | SQLAlchemy 2.1 support is merged upstream (`< 2.2.0`, PR #5120) but **not released**; the async-engine fix PR #5340 is open. Revisit when an instrumentation release ≥ 0.67 supports 2.1 |
| `openapi-typescript` 7.13.0 declares `typescript ^5.x`; fails on 7.0.2 | TypeScript stays on 5.9.x | A release supporting TypeScript 6/7 |
| HTTPX 0.29.0 (released 2026-11-26: minimum Python 3.10, `FunctionAuth` exported); Starlette 1.10 `[full]` caps `httpx < 0.29.0` | HTTPX stays on 0.28.1 | After evaluation of 0.29.x |
| HTTPX2 (Pydantic's continuation of HTTPX, 2.16.2) | Not used (P-6 condition). `opentelemetry-instrumentation-httpx` 0.66b2 produced **no spans** for HTTPX2, and `opentelemetry-instrumentation-httpx2` on PyPI is an empty 0.0.0 placeholder | Only by a new decision |
| pnpm 12 blocks unapproved dependency build scripts | None approved; `@parcel/watcher@2.6.0` explicitly denied (§1.5). With the recommended PostCSS integration, no M1 frontend package has a build script (E11) | When dependencies change |
| testcontainers' reaper (Ryuk 0.8.1) reads its port once, without retry, on Docker Desktop | Occasional first-start failure that poisons the session (409 on later starts); serial execution reduces but does not eliminate it (E9, E12). Handled by the approved workaround (§1.6) | Revalidate after **every** testcontainers version change; validate on the CI runner and local Docker Desktop during M1 |
| Two `postcss` versions (8.5.23 inside Next.js, 8.5.25 for `@tailwindcss/postcss`) | Expected; the build is unaffected (E11) | When Next.js or the Tailwind plugin is upgraded |
| Managed PostgreSQL 18 services assign pgvector per minor release (0.8.1 to 0.8.7 observed, E13) | pgvector cannot be pinned on a managed host; CI keeps the pgvector 0.8.1 minimum baseline (§1.1); the Q6 provider must offer PostgreSQL 18 with pgvector ≥ 0.8.1 (§1.7) | After every managed minor upgrade (repeat E13 part B against the hosted version); at Q6 provider selection |
| PostgreSQL 18 is the final major version (P-4) | PostgreSQL-18-only features may be used, deliberately; PostgreSQL 16 compatibility is not required | At the next major-version decision (before PostgreSQL 18 community end of support on 14 Nov 2030) |
| Async psycopg on Windows needs `WindowsSelectorEventLoopPolicy` (deprecated in Python 3.14, removal planned for 3.16) | Windows-host development only; Linux containers unaffected | Python 3.16 |
| `uv python install` writes shims to `%USERPROFILE%\.local\bin` by default | Set `UV_PYTHON_BIN_DIR` in developer setup | — |
| Docker Desktop VM memory ≈ 4 GB | Sufficient for M1; tight for M6 in-process embeddings | M6 |

---

## 6. M1 implementation results (8 Dec 2026)

M1 (Scaffold) was authorized on 8 Dec 2026. All runs below are on the test environment above (Windows 11, Docker Desktop engine 28.1.1). Nothing was committed or pushed. **The GitHub Actions runner has not been used** (see 6.4), so every "CI" result here is the CI steps executed locally.

### 6.1 Versions actually locked

- **`services/backend/uv.lock`:** 67 packages; every direct pin of §2 installed exactly (FastAPI 0.165.0, Starlette 1.10.0, Pydantic 2.14.4, SQLAlchemy 2.0.58, asyncpg 0.32.0, Alembic 1.20.1, Celery 5.7.0, kombu 5.7.0, redis-py 8.2.0, Uvicorn 0.54.0, HTTPX 0.28.1, httpcore 1.0.9, OpenTelemetry SDK 1.45.2 with the four 0.66b2 instrumentations; dev: Ruff 0.17.6, Pyright 1.1.414, pytest 9.2.0, pytest-asyncio 1.5.0, testcontainers 4.15.0). No psycopg, mypy or HTTPX2. `uv lock --check` passes.
- **`pnpm-lock.yaml`:** 103 packages; direct pins exactly as §2 (`pnpm ls -r --depth 0`). `postcss` resolves to 8.5.25 (direct), 8.5.23 (inside Next.js, as in E11) and **8.5.34 (transitive, through Vitest's Vite 8.4.1)** — the third copy is new information, not a direct dependency. No dependency build script ran; pnpm lists only the explicitly denied `@parcel/watcher`.
- **Images:** exactly the §2 digests; backend and web images built from `python:3.14.10-slim-trixie` and `node:26.13.1-slim` by digest.
- **Observation:** npm 11.20.0 (bundled with Node.js 26.13.1) does **not** run `pnpm@12.23.0`'s own `preinstall`/`postinstall` scripts on `npm install -g` ("npm warn install-scripts"); pnpm works without them. They were not enabled.

### 6.2 Acceptance results (RT)

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | `docker compose up` with six healthy services | **Passed (local)** | From empty volumes: `migrate` job, then `up --wait`: ingress, web, api, worker, postgres, valkey all `healthy`, 6 running, 73 s with a warm build cache. Only the ingress publishes a port (`127.0.0.1:8080`) |
| 2 | CI green against both PostgreSQL baselines | **Passed locally; not run on a CI runner** | Ruff, format check, Pyright (0 errors), OpenAPI drift check, pytest **31/31 on `primary` (PostgreSQL 18.7, pgvector 0.8.7) and 31/31 on `minimum` (PostgreSQL 18.2, pgvector 0.8.1)**; frontend typecheck, generated-client check, Vitest 11/11, `next build` |
| 3 | Celery round trip | **Passed** | `python -m eeip.cli ping-worker` → `{"reply": "pong", "echo": "m1"}` in 0.26–0.30 s (prefork worker, Valkey ACL user) |
| 4 | Alembic upgrade and downgrade | **Passed** | Integration tests upgrade → downgrade → upgrade on both baselines; on the running stack `alembic downgrade base && alembic upgrade head`, then services healthy and the round trip repeated |
| 5 | Secret scan clean | **Not met — blocked** | No secret scanner is approved (6.4). Interim check only: none of the 6 generated secrets and no common token pattern occurs in the 107 files git would commit; `.env` is ignored |
| 6 | SSE through ingress → Next.js → FastAPI | **Passed** (streaming; the `stream: false` fallback is not needed) | IP-11 |
| 7 | IP-1 to IP-12 including rotation | **Passed 18/18** on fresh volumes | 6.3 |
| 8 | Ryuk workaround on Docker Desktop and the CI runner | **Docker Desktop: passed. CI runner: not run** | 6.5 |

### 6.3 Forwarding-layer tests (D32-A1), final run on fresh volumes

| Test | Result |
|---|---|
| IP-1 | Client `10.201.0.50` on `edge` → resolved `10.201.0.50` |
| IP-2 | Spoofed `X-Forwarded-For`/`X-Real-IP`/`Forwarded` → resolved `10.201.0.50`; FastAPI saw only `X-Forwarded-For: 10.201.0.50` |
| IP-3 | Forged 64-character and empty markers → resolved `10.201.0.50`; marker never reached FastAPI |
| IP-4 | No marker header or value in any response checked |
| IP-5 | From `edge`: `web`/`api` names do not resolve and their IPs time out; from `app`: `api` does not resolve and its IP is unreachable; host ports 3000/8000 refused |
| IP-6 | `app` workload → Next.js with spoofed XFF, with no marker and with a wrong marker of the correct length → resolved `10.203.0.10` (Next.js); no XFF at FastAPI |
| IP-7 | `internal` workload `10.203.0.70` → FastAPI with spoofed headers → resolved `10.203.0.70` |
| IP-8 | 0 occurrences of either marker value of the rotation in the logs of 2 ingress, 5 web and 1 api containers (logs of recreated containers captured before recreation) |
| IP-9 | Next.js recreated with a 16-byte token → fail closed (resolved `10.203.0.10`); the short token itself is not accepted. Missing, empty and 31-byte cases: Vitest |
| IP-10 | **First execution.** Real rotation with `generate_env.py`. Window: ingress on the old token resolves the client; Next.js accepts old and new. Ingress switched: resolves the client. Window ended: old rejected, new accepted, ingress path resolves the client |
| IP-11 | Events at 0.07 / 1.07 / 2.07 / 3.08 / 4.08 s; `text/event-stream`, `Cache-Control: private, no-store, no-transform`. `X-Accel-Buffering: no` is set by FastAPI (unit test) and consumed by nginx as intended, so it does not reach the client |
| IP-12 | Cookie, `X-CSRF-Token` and POST body arrive unchanged (compared by SHA-256; the endpoint never echoes them) |

Additional checks: Valkey rejects unauthenticated, wrong-password and `default`-user connections and denies admin commands to the `eeip` user; the worker has no external egress (`connect_ex` → 101, network unreachable).

### 6.4 Open items requiring approval

*(8 Dec 2026: all five items below were decided by the user — see 6.7. The original text is kept as history.)*

1. **Secret scanner (acceptance 5).** None is in the approved baseline. Options: gitleaks (pinned binary or image by digest), GitHub secret scanning with push protection (repository setting, no dependency), or trufflehog. Not added.
2. **CI runner (acceptance 2 on the runner; 8, CI part).** `.github/workflows/ci.yml` is written but has never run: running it requires pushing, which is not authorized. It uses **no third-party or GitHub-authored actions** (none is approved); checkout is plain `git` with the read-only job token. Runner label `ubuntu-24.04` (explicit; `ubuntu-latest` is 26.04) — to be confirmed. uv is installed with the runner's preinstalled `pipx`.
3. **Frontend linter.** None approved (ESLint is not in the baseline); the frontend gate is `tsc --noEmit`, Vitest and `next build`.
4. **`migrate` one-shot job.** Migrations and runtime-role passwords run in a seventh Compose service under the `tools` profile (`docker compose run --rm migrate`). `docker compose up` does not start it and starts exactly the six services.
5. **`.pre-commit-config.yaml`** (listed in architecture §10) not created: pre-commit is not an approved tool.

### 6.5 Testcontainers reaper workaround (§1.6, condition 7) — Docker Desktop

The fixture is `ensure_reaper()` in `services/backend/tests/conftest.py`: `Reaper.get_instance()`; on `ConnectionError`, `Reaper.delete_instance()` and force-removal of exactly `testcontainers-ryuk-<SESSION_ID>` via `docker.from_env().containers.get(name)`; up to 5 retries after the first attempt with a 0.5 s × retry back-off; a clear session failure naming the reaper and the last error otherwise; it refuses to run if `TESTCONTAINERS_RYUK_DISABLED` is set.

| Run | Result |
|---|---|
| First integration session (primary) | **Race occurred, recovered on retry 1**; 8/8 passed |
| 8 back-to-back sessions (alternating baselines) | 8/8 sessions passed, no retry needed; 0 leftover containers |
| Abrupt kill (`taskkill /F` while a PostgreSQL container was running) | **Race occurred again, recovered on retry 1**; Ryuk removed the orphaned PostgreSQL container **12 s** after the kill; no reaper left |
| CI runner | **Not run** (6.4 item 2) |

### 6.6 Implementation notes (no decision changed)

- **Bootstrap split.** `vector` is an untrusted extension (superuser only). A local/CI init script (`infrastructure/docker/postgres/initdb/10-bootstrap.sh`, superuser) creates `eeip_migrator` (LOGIN, CREATEROLE, not superuser, no BYPASSRLS), the `eeip` database owned by it, and `vector`. Migration `0001_base` runs as `eeip_migrator`: PostgreSQL ≥ 18 guard; `pg_trgm` and `citext`; roles `eeip_api` and `eeip_worker` (X-9; no passwords in migrations); `REVOKE ALL ON DATABASE … FROM PUBLIC` plus explicit `CONNECT`; `REVOKE ALL ON SCHEMA public FROM PUBLIC` plus explicit `USAGE`. No table privileges and no default privileges (PN-1). Downgrade reverses all of it and leaves `vector`, which belongs to the bootstrap. On managed PostgreSQL the provider's admin role performs the bootstrap steps (§1.7 constraint).
- **Correlation IDs on unhandled errors.** Starlette runs `Exception` handlers outside user middleware, where the correlation ID is no longer set; a pure ASGI middleware inside the correlation middleware returns the problem+json 500 instead.
- **OpenAPI** is not served (`openapi_url=None`); it is exported at build time and checked for drift in CI. Diagnostics routes are excluded from it and mounted only with `EEIP_DIAGNOSTICS_ENABLED=true`.
- **Celery result backend** exists only so the diagnostic ping task can return its result; `task_ignore_result=True` for everything else.

### 6.7 Approved M1 implementation decisions (8 Dec 2026)

| Item | Decision |
|---|---|
| Secret scanning | **Gitleaks approved** as the M1 secret scanner, pinned by verified digest, integrated into CI; any finding fails the check. No floating tags; no other security tools |
| CI runner and push | GitHub-hosted **`ubuntu-24.04`** approved. Commit and push authorized **only to a non-main M1 working branch**, solely to run CI; no push to the main/protected branch, no merge, deploy, release or repository-setting change. Plain-git checkout kept; no third-party actions |
| Frontend validation | **Intentional M1 scope decision:** the frontend baseline is `tsc`, the generated API-client drift check, Vitest and the Next.js production build. **ESLint is not required for M1** |
| `migrate` service | One-shot Compose service under the `tools` profile **approved**: runs only when invoked explicitly, publishes no host port; `docker compose up` starts exactly the six long-running services |
| Pre-commit | `.pre-commit-config.yaml` **deferred** for M1; no pre-commit or other hooks |

**Gitleaks pin and verification (RT, 8 Dec 2026):**
- Version **v8.30.1**, the latest release (`api.github.com/repos/gitleaks/gitleaks/releases/latest`, published 2026-03-21).
- Index digest `sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f`, identical on both official registries: `ghcr.io/gitleaks/gitleaks:v8.30.1` (published by the project's release workflow) and `docker.io/zricethezav/gitleaks:v8.30.1` (maintainer's Docker Hub repository). Platform manifests: amd64 `sha256:b109bc5f…1dbb`, arm64 `sha256:6b2d5224…1815`.
- **Local scan:** `gitleaks dir` over exactly the files git would commit (111 files, ~866 KB): **no leaks found**, exit 0. `gitleaks git` over the existing history (1 commit): **no leaks found**.
- **Negative control:** a planted random `ghp_…` token in a scratch directory → `leaks found: 1`, exit 1 — the scan fails as required.
- **CI:** job `secret-scan` runs `gitleaks git` over the full history of the pushed commit and `gitleaks dir` over the checked-out tree; either finding fails the workflow.

**Ryuk validation script (`services/backend/tests/ryuk_validation.py`).** On a Linux runner the Docker Desktop race is not expected to occur naturally, so recovery is exercised by **fault injection**: the first reaper start really creates `testcontainers-ryuk-<SESSION_ID>`, then raises `ConnectionError` and leaves it half-created; the unchanged `ensure_reaper()` must remove exactly that reaper and succeed on a retry; a PostgreSQL container is started and the process killed, so the *recovered* reaper must remove the orphan. Further checks: normal exit with the fixture's explicit stop; abrupt kill. Local Docker Desktop, two runs: **3/3 and 3/3**; recovery needed 1 and 2 retries (the second attempt hit the genuine Desktop race once); orphans removed after 11.1–11.5 s; reapers gone; 0 leftovers.
- **Finding:** on a *normal* interpreter exit, testcontainers' own `atexit` hook stops Ryuk before it reaps, so a container that was never stopped leaks (observed in a first draft of the script; the two leaked containers were removed by exact name). This is testcontainers behaviour, independent of the §1.6 workaround; the pytest fixture always stops its container through the context manager.
