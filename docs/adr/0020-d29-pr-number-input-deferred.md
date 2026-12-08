# ADR 0020: D29 — PR-number input deferred · Approved · Deviation

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4076) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** spec §4.6 lists "pull request" as an impact-analysis input; MVP App permissions exclude pull requests.
- **Decision:** defer PR-number input to Release 2; keep file/symbol input and change description in MVP.
- **Rationale:** least privilege; no extra token type; consistent with the spec's "later PR metadata". **Trade-offs:** users enter changed files manually in MVP.
