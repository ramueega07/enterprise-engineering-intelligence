# ADR 0026: D34 — Project endpoint permissions and Auditor boundary · Approved (v0.6)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4112) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** per-method project endpoints (§6.2): list returns the caller's projects (Owner/Admin/Auditor: all); details for project members, Owner, Admin, Auditor, otherwise 404; PATCH name/description for Owner/Admin or an own-project lead; DELETE Owner/Admin only. Auditors see project and repository metadata, never source or source-derived data (D10). Auditor health views use organization-level tables with path-free errors; job- and snapshot-level detail only for users with repository access (C1). No new RLS mechanism (D21 unchanged).
- **Rationale:** closes the DELETE ambiguity and a repository-name leak through project details; keeps D10 and D21 intact.
- **K1 clarification (v0.7):** Auditors without repository access receive an empty repository catalog and 404 on repository detail; access-review and C1 health visibility unchanged; no permission expansion.
