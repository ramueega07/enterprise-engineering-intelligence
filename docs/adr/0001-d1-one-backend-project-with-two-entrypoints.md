# ADR 0001: D1 — One backend project with two entrypoints · Approved · Deviation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3937) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** the spec layout has `services/api` and `services/worker`. Both need the same models, migrations, authorization and domain logic.
- **Decision:** one Python project `services/backend` producing one image with two targets/commands (`api`, `worker`).
- **Rationale:** a single source of truth for models, migrations and authorization; no shared-library packaging; workers still deploy and scale independently.
- **Trade-offs:** the API image contains worker-only code (partly mitigated by the optional `local-embeddings` dependency group, installed in the worker target and in the API target only when in-process query embedding is configured — Q9 packaging correction); module discipline must be enforced by review and import rules rather than by repository boundaries.
- **Alternatives:** two projects plus a shared Python package (more packaging and version drift); spec layout with duplicated models (rejected).
