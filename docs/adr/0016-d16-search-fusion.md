# ADR 0016: D16 — Search fusion · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4055) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** weighted Reciprocal Rank Fusion with arm weights by question class, plus deterministic exact-match protection (exact symbol name, qualified name, full path or file name matches in authorized repositories pinned first, capped). k, weights and cap from the M6 benchmark.
- **Rationale:** no score calibration; tolerant of pending embeddings; protects exact identifier lookups. **Trade-offs:** pinning may over-promote common names — capped and benchmarked.
