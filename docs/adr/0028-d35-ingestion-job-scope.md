# ADR 0028: D35 — Ingestion job scope · Approved (v0.7)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4125) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** exactly four job types with required/forbidden relationships enforced by `job_scope` (§3.3.4); `repository_id` nullable only for `discover`; `installation_id` (composite FK) for `discover`; `embedding_model_id` for `embed`; one active discovery per installation and one active deletion per repository; R4 extended to CHECK-guaranteed non-null columns, enforced by the schema guard.
- **Rationale:** discovery jobs become representable without weakening tenant integrity; the approved background model switch gets an explicit target.
- **Trade-offs:** a new job type requires a migration (intended).
- **Amendment D35-A1 (v1.0):** "one active discovery per installation" becomes one pending and one running per installation (A7 record below). The four job types and `job_scope` are unchanged.
