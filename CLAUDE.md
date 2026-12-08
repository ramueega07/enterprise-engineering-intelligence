# CLAUDE.md — working rules for this repository

- **Authority:** `docs/INITIAL_ARCHITECTURE.md` (frozen v1.1) and `docs/TECH_DECISIONS.md`. Never modify
  `PROJECT_SPEC.md`. Do not reopen approved decisions (D1–D40, G1, D32-A1); a genuine blocker or design change is
  stopped and raised for approval, never worked around.
- **Milestones:** implement only the authorized milestone. M1 is the scaffold; identity, tenancy, GitHub and
  ingestion start in M2 or later. Roles are created in the milestone that first needs them (X-9).
- **Dependencies:** only the exact versions and image digests in `TECH_DECISIONS.md`. No new dependency, upgrade,
  lockfile refresh or pnpm build script without approval. No psycopg, no mypy, no HTTPX2, no `@tailwindcss/cli`.
- **Database:** application roles get explicit grants only (PN-1, no `ALTER DEFAULT PRIVILEGES`); state changes
  and their audit events share one transaction (`eeip.db.transaction`, D31); primary keys are UUIDv7 from the
  application (D20).
- **Forwarding layer (D32-A1):** the ingress marker is never logged, returned to a browser, or trusted from a
  client; Next.js does header hygiene only (D19); Uvicorn trusts only the Next.js address.
- **Tests:** Ryuk stays enabled; keep the §1.6 reaper fixture as written and revalidate it after any
  testcontainers change. Run backend tests against both PostgreSQL baselines (`EEIP_TEST_PG_BASELINE`).
- **Git:** do not commit or push without explicit authorization.
