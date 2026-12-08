# ADR 0003: D3 — Org-scoped API paths · Approved · Deviation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3955) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** spec routes are flat (`/projects`) and also require that client-supplied organization IDs are never trusted.
- **Decision:** `/api/v1/orgs/{org_id}/…` with membership verified on every request.
- **Rationale:** tenant explicit in every call, easy to audit and test, simple caching and routing.
- **Trade-offs:** longer URLs; clients must know the org ID (from `/me`).
- **Alternatives:** `X-Organization-Id` header (implicit, easy to forget in tests); org stored in session (awkward for multi-org users).
