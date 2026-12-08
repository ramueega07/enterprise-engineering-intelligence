# ADR 0019: D25 — GitHub credentials · Core Approved (part of D2) · Refinements Approved (v0.6)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4070) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Core:** per-job, repository-scoped, read-only installation tokens; memory only; never persisted; revoked at job end.
- **Refinements:** in-job refresh before expiry (never across jobs); credential model distinguishing the securely stored App private key, the memory-only App JWT, the metadata-only discovery token and the repository-scoped sync token; the API never mints installation tokens (§5.4.0).
- **Rationale:** least privilege per job type; closes the discovery gap; reliable long jobs. **Validation pending:** §9 GitHub items.
