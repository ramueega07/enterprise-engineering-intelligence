# ADR 0008: D21 — Repository-scoped RLS · Approved — conditional on M5/M6 performance validation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3995) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** review requires that a private repository is never exposed through an authorization bypass. The v0.3 review pointed out that `app.repo_ids` is application-supplied, so RLS based on it is not independent of the application.
- **Decision:** restrictive RLS policy on content tables for `eeip_api`, using `app.repo_ids` set per transaction by one context function from `authorized_repository_ids()`; workers use a separate role limited to organization scope. The application predicate remains **mandatory** in every content query.
- **Security claim (exact):** defence in depth against **accidentally** omitted authorization filters, missing context and leftover pooled context. **No claim** of protection against a wrong authorization result, arbitrary SQL, SQL injection or a compromised API process (§3.8.4).
- **Rationale:** cheap, declarative second check for the most likely failure mode (a forgotten filter in new code).
- **Trade-offs:** possible query-plan impact; large arrays for admins; more complex migrations; risk of over-trusting it — mitigated by testing the application layer alone (§3.8.7).
- **Remaining limitation:** a compromised API process can read data reachable by `eeip_api`. Stronger boundaries (signed context verified in the database, per-tenant roles, separate data-access service) are [Future] options, not planned for MVP.
- **Alternatives:** organization-level RLS only (v0.1) — retained as fallback if performance fails validation.
