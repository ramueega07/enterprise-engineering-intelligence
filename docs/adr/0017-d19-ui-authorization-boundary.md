# ADR 0017: D19 — UI/authorization boundary · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4060) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** Next.js is UI only; FastAPI is the sole authorization authority. No authorization in Next.js middleware; no data-touching server actions or route handlers; authenticated data fetched client-side; no caching of authenticated responses. Forwarding and streaming details: D32.
- **Rationale:** one enforcement point for D5, D21, D26, D28 and D34. **Trade-offs:** less use of Next.js server features.
