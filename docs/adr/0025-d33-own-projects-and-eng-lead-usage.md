# ADR 0025: D33 — "Own projects" and Eng Lead usage · Approved (v0.6)

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4107) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** "own projects" = organization role `eng_lead` **and** project role `lead` (A2); Eng Lead usage view limited to own usage until project attribution exists (U2, revisit at M7); Eng Lead cannot add or remove project members (D23 option A).
- **Rationale:** no role expansion in either direction; matches the schema (no project attribution in `model_usage_events`).
