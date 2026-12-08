# ADR 0033: D37 — Webhook processing and installation routing · Approved (v0.7)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4165) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** the API verifies HMAC on the raw body, records each delivery once with minimal `event_data`, and enqueues `process_webhook`; the worker routes through the global `installation_routes` table (API INSERT only in the install callback; worker SELECT only; maintenance DELETE — removed in v1.0 by A3, routes now go only by cascade; kept for the installation's lifetime), handles unknown mappings by bounded retry then `ignored`, and processes installation lifecycle events idempotently.
- **Rationale:** resolves the conflict between webhook handling and RLS (no organization context, no user from which to derive repository scope) without adding a privileged API path.
- **Trade-offs:** **GitHub-initiated revocation takes effect after queue processing latency**; admin-initiated disconnect stays immediate.
- **Amendments (v1.0):** see the A1–A4 record below.
