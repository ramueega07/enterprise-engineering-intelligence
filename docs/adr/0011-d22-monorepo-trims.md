# ADR 0011: D22 — Monorepo trims · Approved · Deviation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4023) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** omit `packages/ui` until a second frontend exists; replace hand-written `packages/shared-types` with generated `packages/api-client`.
- **Rationale:** avoids empty packages and drift-prone duplicated types.
- **Trade-offs:** none significant; both can be added later.
