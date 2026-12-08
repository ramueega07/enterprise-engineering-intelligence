# ADR 0012: D23 — Who manages project membership · Approved (option A)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4029) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Context:** adding someone to a project grants access to its repositories, so membership is an access grant.
- **Option A (recommended):** Owner/Admin only in MVP.
- **Option B:** Eng Leads may add or remove existing org members on their own projects (audited), but cannot assign repositories.
- **Trade-off:** A is safer and simpler; B reduces admin workload.
