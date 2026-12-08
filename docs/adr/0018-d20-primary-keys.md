# ADR 0018: D20 — Primary keys · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4065) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** UUIDv7 generated in the application by one helper; native `uuid` columns; chronological ordering and cursors by `(created_at, id)`; database default only if native UUIDv7 is available, otherwise none. Idempotency stays on natural unique keys.
- **Rationale:** index locality on large tables; ID known before insert; non-enumerable. **Trade-offs:** 16-byte keys; IDs reveal approximate creation time (low sensitivity; authorization never relies on ID secrecy).
