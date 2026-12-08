# ADR 0002: D2 — Git ingestion with scoped tokens · Approved with conditions · Deviation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3945) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** the spec says "fetch changed files" without fixing a method. Fetching through the REST Contents API costs one call per file and hits rate limits on real repositories.
- **Decision:** blobless partial fetch over HTTPS using a per-job installation token scoped to one repository and read-only permissions, supplied through `GIT_ASKPASS` in the git subprocess environment; REST/GraphQL for metadata.
- **Conditions (from review):** tokens never in remote URLs, `.git/config`, process arguments, logs or persistent storage; explicit cleanup and worker isolation (§5.4).
- **Rationale:** far fewer API calls; cheap diffs and history for ownership and hotspots; incremental sync based on SHAs is natural.
- **Trade-offs:** git binary and workspace management in workers; the token is briefly present in one subprocess's environment (residual risk accepted with isolation controls); workspace disk usage.
- **Alternatives:** REST/GraphQL file fetching (rate limits, no cheap history); `http.extraHeader` via environment config (equivalent exposure; fallback); token in URL (rejected).
- **Validation pending:** request fields for scoping, revocation endpoint, git version for environment-based config, askpass behaviour.
