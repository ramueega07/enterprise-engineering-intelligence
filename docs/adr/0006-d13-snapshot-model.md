# ADR 0006: D13 — Snapshot model · Approved · Deviation (refinement)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3979) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** the spec suggests uniqueness on `repository_id + commit_sha + file_path + chunk_index`, which duplicates unchanged files for every commit.
- **Decision:** blob-keyed `file_versions`, `index_snapshots`, a publish gate with tree verification, atomic switch, enrichment after publish (§3.2).
- **Rationale:** no duplication; idempotent retries; citations provably resolve to the exact commit; graph switches atomically with code.
- **Trade-offs:** more tables and a more complex publish step; single active snapshot only in MVP.
- **Alternatives:** per-commit chunk copies (storage and embedding cost); mutable in-place updates (no atomicity, citations can drift).
