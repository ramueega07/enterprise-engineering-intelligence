# ADR 0015: D14 — Job state and generation-fenced leases · Approved (clock rule approved in v0.6)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4048) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** PostgreSQL `ingestion_jobs` is the source of truth; Celery/Redis carries job IDs only. Enqueue after commit; atomic claim incrementing `lease_generation`; heartbeats bound to the generation; reconciler that re-enqueues lost messages and reclaims expired leases by incrementing the generation; partial unique indexes for at most one pending and one running sync per repository; publish fencing after locking the job row then the repository row, verifying generation, running status, `lease_expires_at > clock_timestamp()`, repository status and base commit. All lease arithmetic uses `clock_timestamp()` (§2.8.1).
- **Rationale:** survives Redis loss and worker crashes; duplicate deliveries are harmless; a stale worker cannot publish, even when its lease expired during a lock wait.
- **Trade-offs:** more columns and a reconciler; lease values need tuning (M4).
- **Alternatives:** Celery result backend as state (not durable or queryable); PostgreSQL-only queue (deviates from the spec's Redis + Celery stack); Temporal (extra service, conflicts with D27); `now()`-based expiry checks (pass incorrectly after lock waits).
