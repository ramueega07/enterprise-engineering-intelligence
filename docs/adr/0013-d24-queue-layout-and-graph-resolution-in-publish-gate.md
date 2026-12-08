# ADR 0013: D24 — Queue layout and graph resolution in publish gate · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4036) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** queues `sync`, `embed`, `maintenance`; parsing and graph resolution inside the sync job before publish.
- **Rationale:** workspace and token never leave one job; graph and code switch atomically; fewer moving parts.
- **Trade-offs:** longer publish for large repositories; separable later if measurements show a need.
