# ADR 0027: D14 corrections A and B · Approved (v0.7)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4118) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **A — Heartbeat expiry:** the heartbeat additionally requires `lease_expires_at > clock_timestamp()`, runs on a separate connection with bounded `lock_timeout`/`statement_timeout`, and its interval is at most one third of the lease. An expired lease can never be revived, even before the reconciler reclaims it (§2.8.1).
- **B — Fenced writes:** every job write transaction first locks and checks its job row (generation, `running`, unexpired lease) and, for repository-scoped jobs, the repository row (status and `deletion_pending`); completion is fenced the same way; lock order is job rows before repository rows; fenced writes have strict duration limits and database timeouts; provider usage is recorded in unfenced two-phase rows keyed by a stable `provider_call_id`. Per-job-type rules, the revocation/deselection transaction, `deletion_pending` and observed-at guards, GC with `last_touched_at`, and lifecycle race tests are in §2.8.2–§2.8.3.
- **Rationale:** a stale worker can neither revive its lease nor commit any write after being fenced out; deletion cannot race new content; every billable call is accounted for.
- **Trade-offs:** more locking discipline and timeouts to tune (M4); one extra indexed check per write transaction.
