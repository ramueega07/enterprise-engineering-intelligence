# ADR 0014: D26 — Withholding stored answers after access loss · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4042) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** messages whose cited repositories are no longer all readable by the user are returned without content.
- **Rationale:** stored answers are derived from code; access loss must apply to them.
- **Trade-offs:** users lose history they previously saw; acceptable for a security-first product.
