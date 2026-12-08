# ADR 0021: D30 — Creator-lead rule · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4082) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** an Eng Lead who creates a project is added as its `lead` in the same transaction (audited, reason `creator`). The rule grants no other permissions; all lead rights come from §5.2 and D23 option A.
