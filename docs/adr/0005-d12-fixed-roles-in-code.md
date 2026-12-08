# ADR 0005: D12 — Fixed roles in code · Approved · Deviation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3971) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** the spec lists `roles / permissions` tables.
- **Decision:** five fixed roles stored on `organization_members.role`; permission matrix as a versioned code module with generated tests.
- **Rationale:** less UI, migration and test surface; permissions reviewed in code review.
- **Trade-offs:** no custom roles until added later (additive change).
- **Alternatives:** DB-configured roles now (more surface, little MVP value).
