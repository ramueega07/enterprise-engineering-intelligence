# ADR 0031: D39 — Durable sync requests · Approved (v0.9)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4149) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** the API cannot create sync jobs for repositories outside `app.repo_ids` (`selected`, `error`) under `repo_scope_api`, and D38 is limited to lifecycle operations.
- **Decision:** the API records a request by incrementing `repositories.sync_request_generation` in the selection/reindex transaction (with audit); a worker materializes it under organization scope (`ON CONFLICT DO NOTHING` into the pending-sync index, then `sync_handled_generation = GREATEST(…)`), with a completion hint and the R4 reconciler for recovery. A sync job's target is chosen after its successful claim, so any run claimed after a request committed satisfies it; a request arriving during a running sync produces a follow-up pending sync. `sync_handled_generation` means *materialized*, not *succeeded*. Health shows request-pending, job queued/running and last-sync-outcome separately. B1 repository-condition failures cancel the job.
- **Rationale:** no privilege expansion; PostgreSQL remains the source of truth (D14); requests cannot be lost or overwritten by older workers (monotonic counters, no timestamp identity).
- **Trade-offs:** a short, bounded delay before the job exists (hint: seconds; worst case one R4 cycle); occasionally one redundant follow-up sync.
- **Alternatives rejected:** extending `eeip_lifecycle` with sync-job creation (widens D38); timestamp-based request identity (ties and clock steps can lose requests).
