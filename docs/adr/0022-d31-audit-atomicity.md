# ADR 0022: D31 — Audit atomicity · Approved (v0.6)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4086) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** state-changing operations write audit events in the same transaction; audited reads commit their audit event before returning data and fail closed; no-state-change events use their own transaction; background jobs follow the same rule (§5.6).
- **Rationale:** a trustworthy audit trail. **Trade-offs:** audit-table health becomes operationally critical.
