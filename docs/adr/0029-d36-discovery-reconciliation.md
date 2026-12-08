# ADR 0029: D36 — Discovery reconciliation · Approved (v0.7)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4132) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** a discovery job revokes selected/ready repositories absent from a successfully completed, complete listing, via the revocation transaction; failed or partial listings never revoke; the observed-at guard (with explicit `IS NULL` handling) prevents acting on a listing older than webhook observations.
- **Rationale:** a missed removal webhook can no longer leave de-scoped content readable. Paginated listings are not atomic; the conservative guard and later runs correct anomalies; errors fail closed.
- **Trade-offs:** a rare false revocation requires admin re-selection.
- **Amendment A5 (v1.0):** absence from a complete listing no longer revokes directly; it places an access hold and triggers repository-level verification, so a pagination miss causes at most a short hold, never a false revocation (A5 record below). Fail-closed handling of failed or partial listings is unchanged.
