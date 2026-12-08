# ADR 0023: D32 — Trusted-proxy IP handling and SSE plan · Approved (v0.6)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4091) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** Next.js overwrites forwarded-IP headers; middleware may normalize headers only (never authorization); FastAPI is internal-only and trusts forwarded headers only from configured proxies; SSE headers `private, no-store, no-transform`, `X-Accel-Buffering: no`, keep-alives; M1 smoke test; `stream: false` fallback; a pass-through route handler needs separate approval (§2.7.1).
- **Rationale:** correct audit IPs and rate limiting; no cross-user caching of streams. **Trade-offs:** middleware exception requires review discipline; fallback degrades UX.
- **Amended by D32-A1 (v1.1):** the client-IP statement above ("Next.js overwrites forwarded-IP headers") is superseded; see the D32-A1 record. The SSE, caching and FastAPI trust-rule parts stand unchanged.
