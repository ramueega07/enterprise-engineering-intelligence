# ADR 0007: D17 — Embedding runtime · Approved (revised)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3987) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** v0.1 proposed a separate HTTP embedding server to keep PyTorch out of the worker image. Review asked to avoid an extra service in initial development while keeping the abstraction.
- **Decision:** `EmbeddingProvider` with `InProcessEmbeddingProvider` (development default, inside `embed` workers for chunks and inside the API for query embedding per Q9; optional dependency group installed accordingly), `FakeEmbeddingProvider` (tests/CI), hosted adapters (consent-gated), and `HttpEmbeddingProvider` as an independently deployable option for later scaling.
- **Rationale:** no extra service now; CI stays fast; scaling path preserved.
- **Trade-offs:** larger worker image and per-process model memory; mitigated by low `embed` concurrency and the optional dependency group.
- **Alternatives:** HTTP server from day one (extra service); hosted-only embeddings (egress and cost).
