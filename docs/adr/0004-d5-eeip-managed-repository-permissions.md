# ADR 0004: D5 — EEIP-managed repository permissions · Approved with conditions

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 3963) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** GitHub has its own permission model; mirroring it needs per-user GitHub authorization and continuous sync.
- **Decision:** access comes from EEIP project assignments; Owners/Admins can read all selected repositories.
- **Conditions (from review):** security implications documented (§5.3.2); assignment admin-controlled, confirmed for private repositories, audited, and tested (§5.3.3–5.3.4); no authorization bypass (layered enforcement, §5.3.1, §3.8).
- **Trade-offs:** EEIP access can diverge from GitHub; offboarding must be done in EEIP too.
- **Alternatives:** full mirroring (complex, more GitHub permissions, deferred); optional GitHub-access restriction per repository (deferred).
