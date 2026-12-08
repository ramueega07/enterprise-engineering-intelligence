# EEIP — Initial Architecture and Implementation Reference

| | |
|---|---|
| **Product** | Enterprise Engineering Intelligence Platform (EEIP) |
| **Document** | Initial architecture and implementation plan |
| **Version** | 1.1 — **frozen architecture baseline v1.0** (accepted 24 Nov 2026; amendments A1–A9) **+ approved amendment D32-A1** (27 Nov 2026) |
| **Date** | 27 November 2026 |
| **Source of requirements** | [`PROJECT_SPEC.md`](../PROJECT_SPEC.md) v1.0 (21 November 2026) |
| **Status** | **Frozen architecture baseline (accepted 24 Nov 2026).** **Architecture decisions D1–D40 and G1 approved**, plus the v1.0 amendments A1–A9 (D37 webhook reliability, operator replay, routing invariant, webhooks-as-hints with generation-fenced access holds, D36 discovery amendment, R8 reconciler, D14-A2, D35-A1, privilege and policy baseline PN-1/PN-3a, revocation semantics RL-1 to RL-5) (§11, §12). **Deferred:** OD-4 repository-assignment behaviour after revocation and DD-1 initial discovery hand-off (both decisions required before M3), and the other items in §12.3. D21 remains conditional on M5/M6 performance validation. **PostgreSQL major version: 18** (P-4, decided 8 Dec 2026; `docs/TECH_DECISIONS.md` §1.7). **Q6:** hosting model approved — managed PostgreSQL; concrete provider and region deferred to the shared-deployment stage. **Amendment D32-A1 (27 Nov 2026):** an EEIP-operated nginx ingress is the trust anchor for the client IP (§2.7.1). **Pre-M1:** P-7 validation completed (26–27 Nov 2026, results in `docs/TECH_DECISIONS.md`); P-5 (final local baseline PostgreSQL 18.7 / pgvector 0.8.7) and PG-2 (CI: 18.7 / 0.8.7 primary, 18 / pgvector 0.8.1 minimum; revised 8 Dec 2026) authorized; P-6 dependency pins approved. **Milestone 1 has not started and is not yet authorized.** No application code exists yet. |

> **How to read this document.**
> - **[MVP]** marks scope in Release 0 + Release 1. **[Future]** marks later releases or optional enhancements.
> - **[Deviation]** marks a departure from `PROJECT_SPEC.md`. Every deviation has a decision record in [§11](#11-decision-records).
> - Decision status labels (used in §11 and §12):
>   - **Approved** — accepted in review; may carry conditions that are written into this document.
>   - **Proposed** — the architect's recommendation; still needs your approval.
>   - **Spec-aligned** — follows `PROJECT_SPEC.md` directly; listed for completeness.
>   - **Deferred** — deliberately not decided yet; each deferred item has a deadline (§12.3).
>   - **Superseded** — a proposal from the review rounds that was replaced and must not be applied (§12.5).
> - **Validation status labels (§9):** **documentation-checked** — compared with current official documentation only; **runtime-verified** — confirmed by a test on the selected version. **Nothing in this document is runtime-verified yet, except the §9.1 pre-M1 results recorded in `docs/TECH_DECISIONS.md` (v1.1).**
> - **[Verify]** marks a library feature, API capability or version that must be confirmed against current official documentation before implementation. An approved decision can still contain [Verify] items; approval covers the direction, not unchecked facts.
> - No versions or prices in this document are authoritative.

### Change log

| Version | Date | Changes |
|---|---|---|
| 0.1 | 22 Nov 2026 | Initial architecture |
| 0.2 | 22 Nov 2026 | Review refinements: (1) security implications and controls for EEIP-managed repository permissions, admin-only repository assignment, access review, repository-scoped RLS (§5.3); (2) exact GitHub token handling for git, workspace cleanup and worker isolation (§5.4); (3) embeddings: in-process local provider for development, HTTP server as optional later deployment (§4.7, D17); (4) tenant-integrity review with mandatory composite foreign keys and RLS `WITH CHECK` (§3.8); (5) snapshot records, publish gate, pending-embedding behaviour, citation correctness and failure recovery (§3.2); (6) one language first, infrastructure introduced only when a milestone needs it (§2.5, §7); (7) decision records with approval status (§11) |
| 0.3 | 22 Nov 2026 | (1) D21 claims corrected: repository-scoped RLS is defence in depth against omitted filters, not an independent boundary; explicit table of what it does and does not protect against; documented limitation for a compromised API process; context-handling rules; tests for missing, incorrect and widened context; both layers tested separately (§3.8.4, §3.8.5, §3.8.7, §5.3); (2) graph edge integrity: scope and type of both endpoints enforced by composite FKs, allowed edge shapes by CHECK, package-only cross-repository edges, repository-scoped `owner` nodes, file-derived edges bound to source file versions, traversal authorization rules and tests (§3.3.3, §3.8.6, D28); (3) decision register updated (§11, §12) |
| 0.4 | 22 Nov 2026 | (1) D28 scope identity: explicit `scope_type` (`repository` / `organization`) on graph nodes and on both edge endpoints; CHECK `node_scope`; five-column composite FKs; fully enumerated CHECK `edge_shape` that compares `scope_type` and no longer relies on repository and organization UUIDs being distinct; `DEPENDS_ON → package` remains the only cross-repository edge; services stay in `service_mappings` (now listed under repository-scoped RLS); `graph_nodes` RLS exception keyed on `scope_type`; worked examples, API example and integrity tests for both scope types incl. a UUID-collision fixture (§3.3.3, §3.8.3, §3.8.6, §3.8.7, §6.3); (2) column naming: physical name `organization_id` used for every schema column and in all SQL; `org_id` kept only for the API path parameter, API JSON fields and the `app.org_id` setting (§3, §4.5, §5.3.1); (3) D8 approved: GroqCloud initial hosted development LLM, Ollama optional local, LLM and embedding providers independent, external egress off until Owner consent; Groq validation items added to §9 (§4.7, §9, §11, §12). D21 limitations, the mandatory application predicate and D28 authorization rules unchanged. |
| 0.5 | 22 Nov 2026 | (1) Graph identity immutability: identity columns of `graph_nodes` and identity columns of `graph_edges` (including `id`) immutable, enforced by column privileges, `BEFORE UPDATE` triggers that reject identity changes for all roles while enabled (disabling requires table ownership and a reviewed migration), and `ON UPDATE NO ACTION` FKs; delete-and-recreate as the only way to change identity; tests for nodes with and without edges (§3.3.3, §3.8.7); (2) shared package visibility rule — visible only through an active `DEPENDS_ON` edge from an authorized repository, otherwise 404 identical to non-existent — and disclosure tests (§3.8.6, §3.8.7); (3) D28 record and register updated; (4) architecture approval stage: D1, D3, D4, D6 order, embedding egress default, D9–D13, D21 (conditional on M5/M6 performance validation), D22–D24, D26, D28, L1 and Q1–Q9 recorded as approved in §11 and §12 using the previously documented recommendations; status labels in §2.4, §3.8.3, §4.7, §5.3.5, §6.1 and §8.3 aligned; §12 renamed "Decision approvals". No design, schema or roadmap changes. |
| 0.6 | 22 Nov 2026 | Remaining decisions approved and recorded. Version raised because approved content adds design detail. (1) D14 approved with the generation-fenced job protocol and the `clock_timestamp()` clock rule — new §2.8.1, job state diagram (advisory lock and `superseded` job state replaced by atomic claim and coalescing), `ingestion_jobs` lease columns and partial unique indexes (§3.3.4), publish gate step 4 and failure table (§3.2.3, §3.2.6), §4.1; (2) D16, D19, D20 approved (§2.4); (3) D25 core approved as part of D2, refinements approved — new §5.4.0 credential model, §2.6, §3.4, §5.4.1, §5.4.3, §5.4.4; (4) D29 recorded (PR-number input deferred to Release 2) — §1.4, §4.9, §6.3, §7 M9, §8.4; (5) D30 creator-lead rule (§3.3.1, §5.2, §5.6); (6) Q9 packaging correction (§4.7, §10, D1, D17); (7) register rule and dependency notes (§11.1); (8) D31 audit atomicity (§2.7, §5.3.3, §5.6); (9) D32 trusted-proxy IP handling and SSE plan — new §2.7.1, §5.1, §6.1; (10) D33 "own projects" (A2) and Eng Lead usage (U2) — §5.2, §3.3.5; (11) D34 per-method project endpoints, Auditor metadata/source boundary and C1 health views — §5.2, §5.3.4, §6.2; (12) threat-model rows (§5.8), §7 acceptance criteria and §9 validation items updated for the approved items. §9 validation and M1 not started. |
| 0.7 | 22 Nov 2026 | Approved corrections A–F. (A) D14 heartbeat requires `lease_expires_at > clock_timestamp()`, separate connection, bounded timeouts, interval ≤ lease/3, new tests (§2.8.1). (B) D14 fenced writes — new §2.8.2 (B1–B4, per-job-type rules, revocation/deselection transaction, `deletion_pending` and observed-at guards, two-phase usage accounting with `provider_call_id`, GC with `last_touched_at`, timeouts) and §2.8.3 lifecycle race tests; columns `repositories.deletion_pending`, `repositories.metadata_observed_at`, `file_versions.last_touched_at`; `model_usage_events` accounting columns; §2.9 note; §3.2.5. (C) D35 `ingestion_jobs` job scope (§3.3.4), revised R4 and R9, schema-guard checks and D35 integrity tests (§3.8.1, §3.8.7), `embedding_models` fully defined with access rules, global-table privilege table (§3.1). (D) K1 Auditor catalog clarification (§6.2, D34). (E) D36 discovery reconciliation (§2.6, §2.8.2). (F) D37 webhook processing in a worker task with global `installation_routes` — §2.6, new §4.1.1, §4.1 sequence, §3.3.4, §3.8.3 role boundaries, §5.8, §6.2; GitHub-initiated revocation after queue latency, admin disconnect immediate. Also: §5.7, §7 M3/M4 acceptance criteria (commit-history consistency recorded as an M4 follow-up), §8.1/§8.2 risks, §9 validation items, §11 register and records, §12 approvals and open items. No RBAC permissions added; automatic removal of project assignments on revocation not added. §9 validation and M1 not started. |
| 0.8 | 22 Nov 2026 | D38 approved: separate management-purpose authorization for immediate admin revocation/deselection. New §3.8.3.1 (role `eeip_lifecycle` with no content grants, column-limited grants, command-specific restrictive policies on `app.repo_management_ids`, guard trigger, policy-combination explanation, derivation from verified Owner/Admin membership, API transaction sketch); corrected the v0.7 §3.8.3 statement that admins' `app.repo_ids` covered the affected rows; §2.8.2 API path note and §2.8.3 concurrency tests; §3.1 roles table; §3.8.4 limitation row; §3.8.5 context rule; §3.8.7 schema-guard checks; §5.3.1 content-vs-management note, §5.3.3 control, §5.3.4 D38 test table; §6.2 connector DELETE and repository PATCH; §7 M3 acceptance; §8.1 risks; §9 validation items; §11 register and D38 record; §12 approval and v0.7 open item marked resolved. No other decision changed. §9 validation and M1 not started. |
| 0.9 | 23 Nov 2026 | Approved: D38 corrections C1–C8, D39, D40 (frozen candidate-list algorithm) and G1. §2.6 steps 3–5 (durable sync requests; target after claim; drift via R2); §2.8.1 (G1 message format; target chosen after claim; completion hint); §2.8.2 (B1 failure semantics; per-revocation-event deletion key; D39 request and materialization transactions; scheduled tasks → D40); §2.8.3 (D39 tests); **new §2.8.4** (D40: reconcilers, maintenance read access, `eeip_scheduler` connection model, advisory-lock allocation, frozen candidate-list cycles, cursor advancement and completion bound, worker re-validation, recovery table, `reconciler_cycle_items` indexes/cleanup/retention, tests); **new §2.8.5** (G1 Celery trust boundary); §3.1 (`eeip_maintenance`, `eeip_scheduler`, bookkeeping tables, connection and pool rules); §3.2.2 diagram label; §3.3.2 (`repositories` D39 columns, CHECK, R2/R4 partial indexes); §3.3.4 (`target_commit_sha` as hint, `attempts` default, R1 partial index, defaults rule); §3.8.3 role boundaries; §3.8.3.1 (C1, C2 policies, C4 trigger and safeguards, C6, documentation-verification status, transaction sketch assertions); §3.8.4 rows; §3.8.5 lint rules; §3.8.7 schema-guard checks; §5.3.4 C2–C4/C7 tests; §6.2 and §6.3 (index requested; three-state health view); §7 M3/M4; §8.1 risks; §9 (PostgreSQL version open with ≥ 16 constraint, D38/D40/Redis items); §11 register and records (D14 G1, D38 corrections, D39, D40); §12 approvals and open items (sync-job creation resolved by D39; PostgreSQL version and runtime verification listed). §9 validation and M1 not started. **D40 clarifications (24 Nov 2026, within v0.9, no decision change):** advisory locks documented as transaction-level **batch-level serialization** with interleaving invocations and the correctness argument; initialization and batch SQL now take the try-lock and re-read the persisted cycle and cursor under `FOR UPDATE`; exact `item_count` captured by a single data-modifying `WITH … RETURNING` statement within the atomic initialization transaction; recovery table and D40 tests updated; §9 item added. **Further D40 precision (24 Nov 2026, within v0.9):** all D40 initialization and batch transactions explicitly `READ COMMITTED` (rationale, tests and §9 item); try-lock contention clarified — a losing invocation rolls back and ends its run, and only a later lock holder processes the persisted active cycle; recovery-table and race-test rows corrected. |
| 1.0 | 24 Nov 2026 | **Approved amendments A1–A9** from the post-v0.9 review rounds. **A1 (D37 webhook reliability, W-1 to W-7):** delivery claim generation and lease, fenced processing, `retry_wait`/`failed` states, bounded retries, durable compensation, delivery sweep, idempotent effects, replay limits, terminal-only retention, column-limited worker UPDATE (§4.1.1, §3.3.4, §3.1). **A2 (W-12r):** operator replay with `eeip_operator`, per-person non-inheriting logins, transition trigger and same-transaction `operator_audit_events` (§4.1.2, §3.1, §5.6). **A3 (W-13r, W-13c):** routing invariant with an organization-bound deferrable `NO ACTION` FK, cleanup by deleting the installation, `ns_route` advisory protocol for receipt, replay and cleanup (§3.3.4, §2.8.4). **A4 (W-9r2, W-11r, W-14r2, W-15r, S-1):** webhooks are hints; generation-fenced access holds with an insert-only ledger; guarded release and revocation; GitHub verification with documented endpoints; readable predicate excludes held repositories; holds persist during suspension (new §2.8.6, §3.3.2, §3.3.4, §5.3.1, §5.4.0). **A5 (W-10r):** D36 amended — listing presence releases holds, listing absence yields candidates only, only pull observations stamp `metadata_observed_at`, installation check first, every discover job verifies held repositories (§2.8.2). **A6 (R8r):** unverified-hold reconciler R8 requesting discovery (§2.8.4). **A7 (D35-A1, D14-A2):** discover uniqueness split into one pending and one running per installation with a shared insert statement and completion hint; reclaim and fenced retry become `cancelled` (`superseded_by_pending`) when a pending sibling exists; exact claim-conflict handling (§2.8, §2.8.1, §3.3.4). **A8 (PN-1, PN-3a):** explicit grants only, no default privileges, per-table worker privilege inventory and allow-list test; permissive-policy guard preserving D38 and D40 (§3.1.1, §3.8.7). **A9 (RL-1 to RL-5):** revocation timestamps, snapshot-ordered no-read-after-block (P1) vs bounded in-flight tail (P2), readable-predicate helper, SSE re-check, cache rule and test classes — design definitions only (new §5.3.7). **Documentation (B2):** §9 split by milestone with documentation-checked vs runtime-verified status and merged PostgreSQL rows (X-1, X-7, X-8); items resolved by D38/D39 moved out of the open-items list (X-5); stale "v0.7" wording in §8.2 fixed (X-6); staged role creation recorded (X-9 / OD-12); PostgreSQL selection criteria recorded (OD-1); Q6 deferral kept. **Also:** superseded proposals recorded (§12.5); deferred-section stubs for backup/restore/DR and break-glass with required outcomes and deadlines (§5.9, §5.10); `beat` introduced in M3 for the delivery sweep (§2.5); milestone acceptance criteria (§7), risks (§8), register and records (§11), approvals, deferred decisions and pending authorizations (§12). **OD-4 (repository assignments after revocation) is deferred until before M3; Option B is not implemented and the D38 grant list is unchanged.** Optional enhancements (W-4b, W-13b, PN-2, PN-3b and others in §12.6) are not included. §9 validation and M1 not started. **Clarifications (24 Nov 2026, within v1.0; no decision changed):** `beat` timing made consistent in §2.3, §2.5, §7 and §10 (starts in M3 for the delivery sweep; D40 schedules added in M4); interim local/CI provisioning of per-person operator logins until the credential broker exists (§4.1.2); initial discovery hand-off after the install callback specified and recorded as M3 prerequisite decision **DD-1** with recovery options DD-1a/DD-1b (§3.3.4, §11.1, §12.3, §12.7). **Accepted as the frozen architecture baseline (24 Nov 2026)**; acceptance recorded in the header and §12.2; OD-4 and DD-1 remain deferred; no decision changed. |
| 1.1 | 27 Nov 2026 | **Approved amendment D32-A1** (trusted ingress for the client IP), recorded against the frozen v1.0 baseline. Reason: P-7 runtime validation showed that Next.js 16 passes `X-Forwarded-For`, `X-Real-IP` and `Forwarded` verbatim and cannot observe the client's socket address, so the approved D32 statement "Next.js overwrites forwarded-IP headers" cannot be implemented. Changes: §2.4 frontend row; §2.5 local topology (six containers at M1: ingress added) and networks; §2.7 request diagram; §2.7.1 rewritten (ingress rules, high-entropy ingress marker, Next.js header hygiene, FastAPI trust rule, local development, production note, tests); §5.8 threat row; §6.1 client-IP row; §7 M1 scope, infrastructure and acceptance criteria; §9 note and D32-A1 validation row; §10 project tree; §11.1 D32 row and new D32-A1 row; §11.2 D32 record and new D32-A1 record; §12.2 approval; §13 assumption 5. **Also recorded:** P-6 dependency pins approved (exact versions and evidence in `docs/TECH_DECISIONS.md`); P-7 completed; P-5 and PG-2 authorized (§12.3, §12.4). **Unchanged:** D19 (Next.js remains UI only; its proxy file does header hygiene, never authorization), D27, the SSE and caching parts of D32, and every other decision and deferred item. M1 not authorized. |
| 1.1 (status update) | 8 Dec 2026 | **Status records only; no architecture decision changed.** P-4 decided: **PostgreSQL 18**. P-5 retained as the final local baseline (18.7 / pgvector 0.8.7). PG-2 revised: CI primary 18.7 / 0.8.7; the 16.16 floor replaced by PostgreSQL 18 / pgvector 0.8.1; PostgreSQL 16 compatibility not required. Q6: hosting model approved (managed PostgreSQL); concrete provider and region still deferred to the shared-deployment stage, constrained to PostgreSQL 18 with pgvector ≥ 0.8.1. Updated: header status; §3.1 and §3.8.3.1 version notes; §8.1 D38 risk row; §9 PostgreSQL selection paragraph; §11.1 D38 and Q6 rows; §11.2 D38 C1 note; §12.1 Q6 row; §12.2 new approval table, D38 C1–C8 note and P-6 status note; §12.3 P-4 and Q6 rows; §7 M1 CI scope; §12.4 P-5 and PG-2 rows; §12.7 PostgreSQL open item closed. Evidence and justification: `docs/TECH_DECISIONS.md` §1.1, §1.7 and E13. Original wording preserved where it records history. M1 not authorized. |

---

## Table of contents

1. [Product understanding](#1-product-understanding)
2. [System architecture](#2-system-architecture)
3. [Database design](#3-database-design)
4. [AI architecture](#4-ai-architecture)
5. [Security design](#5-security-design)
6. [API design](#6-api-design)
7. [Development roadmap](#7-development-roadmap)
8. [Risks and improvements](#8-risks-and-improvements)
9. [Technology validation](#9-technology-validation)
10. [Initial project structure](#10-initial-project-structure)
11. [Decision records](#11-decision-records)
12. [Decision approvals](#12-decision-approvals)
13. [Assumptions](#13-assumptions)
14. [Glossary](#14-glossary)

---

## 1. Product understanding

### 1.1 What EEIP is

EEIP is a secure, multi-tenant SaaS platform that connects to an organization's software-engineering systems (GitHub first) and turns fragmented engineering data into trustworthy, evidence-backed intelligence.

The core asset is **not** the chat interface. It is a **reliable, permission-aware engineering knowledge foundation**: an index of code, structure, dependencies and history in which every fact can be traced to a repository, commit SHA, file path and line range. Search, Q&A, dependency maps and change-impact analysis are features built on that foundation. Every later module (incident, DevOps, cloud cost, data reliability, security intelligence) plugs into the same foundation.

### 1.2 Target customer and personas

**Initial customer profile:** software organizations with roughly 20–500 engineers, multiple repositories and services, GitHub (GitLab later), and real pain around onboarding, code ownership and dependency discovery. Highly regulated global enterprises are deliberately excluded at first.

| Persona | Core problem | What EEIP provides | Release |
|---|---|---|---|
| Developer | "Where is X done, and how does it work?" | Hybrid code search; Q&A cited to file, line and commit | MVP |
| Tech lead | "What breaks if I change this? Who should review it?" | Change-impact report: dependents, tests, owners, validation steps | MVP |
| Architect | "What does our system actually look like?" | Dependency graph and technology inventory derived from real code | MVP (basic) |
| Engineering manager | "Where are our engineering risks and bottlenecks?" | Explainable indicators | Subset in MVP, full in Release 3 |
| CTO | "What is our technology risk across teams?" | Cross-repository risk view, later cross-module | Future |
| Everyone (onboarding) | Slow ramp-up on unfamiliar code | Repository summaries and grounded explanations | MVP |

### 1.3 Product principles (from the spec) and how this design honours them

| # | Principle | Design mechanism |
|---|---|---|
| 1 | Evidence before confidence | Structured LLM output with mandatory citations; deterministic citation validator; abstention (§4.6) |
| 2 | Read-only by default | GitHub App with read-only permissions; installation tokens scoped to one repository and read-only (§5.4); no write tools |
| 3 | Human approval for future operational actions | No such actions in MVP; future tool calls authorized independently (§5.5) |
| 4 | Isolation enforced before retrieval | Authorization predicate inside retrieval SQL (mandatory); repository-scoped RLS as defence in depth against omitted filters (§3.8.4, §5.3) |
| 5 | Least-privilege connectors, encrypted credentials | Minimal App permissions; tokens minted per job, memory-only, never persisted (§5.4) |
| 6 | Model-provider independence and cost tracking | Provider-neutral LLM and embedding interfaces; usage events; budgets (§4.7) |
| 7 | Useful without an LLM | Lexical search, file browsing, dependency graph and deterministic impact report work with no model configured |
| 8 | Repository content is untrusted | Never execute repository code; `noexec` workspaces; prompt-injection controls; safe rendering (§5.4, §5.5) |

### 1.4 MVP boundaries

| Area | MVP (Release 0 + 1) | Future |
|---|---|---|
| Identity | Email/password, optional GitHub sign-in, organizations, invitations, projects, five fixed roles, admin-controlled repository access | SSO/OIDC, SCIM, custom roles, GitHub permission mirroring |
| Connectors | GitHub App (read-only), incremental sync | GitLab, Bitbucket, Jira, Confluence |
| Source | Default branch of selected repositories | Multiple branches, PR head indexing |
| Parsing | **Python first**; then TypeScript/JavaScript, Go, Java added one at a time; Markdown; dependency manifests; CODEOWNERS | More languages; semantic indexers in a sandbox |
| Search | Lexical (code-aware full-text + trigram), semantic (pgvector), hybrid fusion, optional in-process reranking | Regex search, saved searches |
| Q&A | Grounded answers with commit-pinned citations, abstention, feedback | Multi-step agents, tool use |
| Graph | CONTAINS, IMPORTS, DEPENDS_ON, OWNED_BY, MODIFIED_IN; manual service mapping | Cross-file CALLS, CALLS_API, IMPLEMENTS, Jira issue nodes |
| Impact | File/symbol input plus optional free-text change description; static traversal + LLM explanation | PR-number input (Release 2, D29), runtime evidence, PR-comment integration |
| Indicators | Deterministic subset | Full Release 3 set, trends |
| Ops | Audit log, access review, usage and cost tracking, connector health | Billing, data residency, Kubernetes |
| Modules | Codebase Intelligence only | Incident, DevOps, cloud, data reliability, security, executive intelligence |

**Explicitly out of MVP:** write actions, autonomous agents, GitLab/Jira/Confluence, PR-level content analysis, billing, Neo4j, Kubernetes, object storage, a separate embedding service, an observability stack in containers.

### 1.5 Long-term vision

A cross-system engineering intelligence layer linking **requirement → code → dependency → deployment → runtime evidence**, where every insight is traceable to source. Combining categories is not a moat; **trust** (citations, permissions, deployment choice) and **links across systems** are. The data model is therefore generic from the start: typed graph nodes, edges with provenance and confidence, and evidence references to immutable revisions.

---

## 2. System architecture

### 2.1 Architectural style

A **modular monolith plus independently scalable workers**, as the spec requires. One Python codebase provides both the FastAPI API process and the Celery worker processes. Modules have strict internal boundaries so a module can be extracted later if load justifies it.

**Infrastructure principle (Approved):** infrastructure is introduced only when a milestone needs it, never because it may be useful later (§2.5).

### 2.2 System context

```mermaid
flowchart LR
  user([Engineer / Admin<br/>browser])
  gh[(GitHub<br/>REST · GraphQL · git · webhooks)]
  llm[[External LLM / embedding providers<br/>optional, consent-gated]]
  local[[Local LLM — Ollama<br/>optional]]
  email[[Email provider<br/>invitations — Q5]]

  subgraph EEIP[EEIP platform]
    web[Next.js web UI]
    api[FastAPI API]
    wrk[Celery workers<br/>in-process local embeddings]
    pg[(PostgreSQL<br/>+ pgvector + pg_trgm)]
    rds[(Redis<br/>broker · rate limits)]
  end

  user -->|HTTPS| web
  web -->|/api/* same-site| api
  gh -->|signed webhooks| api
  api --> pg
  api -->|enqueue| rds
  rds --> wrk
  wrk --> pg
  wrk -->|repo-scoped token: git fetch, metadata| gh
  api -->|LLM calls via gateway| llm
  api -.-> local
  wrk -.->|hosted embeddings, only if enabled| llm
  api -.-> email
```

### 2.3 Container and component view

```mermaid
flowchart TB
  subgraph Web["apps/web — Next.js (UI only, no authorization logic)"]
    pages[Routes: catalog · search · assistant · graph · impact · settings · audit · usage]
    client[Generated TypeScript API client]
  end

  subgraph Backend["services/backend — one Python codebase"]
    direction TB
    subgraph APIproc["API process (FastAPI) — DB role eeip_api"]
      mw[Middleware: correlation ID · session · org context · rate limit]
      routers[Routers /api/v1]
    end
    subgraph Workers["Worker processes (Celery) — DB role eeip_worker<br/>queues: sync · embed · maintenance"]
      beat[Celery beat — from M3: webhook-delivery sweep; from M4: D40 reconciliation, GC, retention]
    end
    subgraph Modules["Domain modules (shared by API and workers)"]
      identity[identity]
      tenancy[tenancy]
      authz[authz]
      audit[audit]
      conn[connectors.github]
      ingest[ingestion]
      sscan[security_scan]
      parse[parsing]
      index[indexing]
      search[search]
      llmgw[llm gateway + embedding providers]
      asst[assistant]
      graph[graph]
      impact[impact]
      ind[indicators]
      fb[feedback]
      usage[usage]
    end
  end

  pg[(PostgreSQL + pgvector + pg_trgm)]
  redis[(Redis)]

  pages --> client --> mw --> routers --> Modules
  Workers --> Modules
  Modules --> pg
  Modules --> redis
  routers -->|enqueue| redis --> Workers
```

**Module boundary rule:** a module accesses only its own tables directly; other modules are called through their service interface. `authz` is the only module that computes repository access, and every content query must receive its output.

**Queue layout (MVP):**

| Queue | Work | Why separate |
|---|---|---|
| `sync` | Everything that needs the git workspace or GitHub credentials: fetch, diff, exclusion, secret redaction, parsing, chunking, import/manifest/CODEOWNERS extraction, graph resolution, verification, snapshot publish; `discover` jobs; the short `process_webhook` task (D37) | Workspace and token never leave this job (§5.4); the publish gate runs here (§3.2) |
| `embed` | Embedding chunks of published snapshots; reconciliation of missing embeddings | Heavy CPU/memory; must not delay sync; holds no GitHub credentials |
| `maintenance` | `delete_repository` jobs after revocation/deselection, garbage collection, retention, lease reclamation, usage reconciliation | Low priority; isolated failures |

v0.1 listed separate `parse` and `graph` queues. They are removed: parsing needs the workspace (moving file content between workers would need shared storage), and graph resolution is part of the publish gate (§3.2). Fewer queues, fewer moving parts.

### 2.4 Component decisions

| Component | Decision | Status | Release |
|---|---|---|---|
| Frontend | Next.js App Router + TypeScript, Tailwind, shadcn/ui, TanStack Query; TypeScript client generated from FastAPI's OpenAPI schema. Next.js serves UI only; `/api/*` is forwarded to FastAPI so cookies are first-party. Guardrails (D19): no authorization in Next.js middleware (convenience redirects only); no data-touching server actions or route handlers; authenticated data fetched client-side; no caching of authenticated responses. Client-IP handling per D32 as amended by D32-A1 (trusted nginx ingress; Next.js performs header hygiene only) and SSE handling per D32 (§2.7.1). | Spec-aligned; boundary **Approved** — D19; forwarding/SSE **Approved** — D32 | MVP |
| Backend | FastAPI + Pydantic; async SQLAlchemy 2.x; Alembic migrations; modules with router / service / repository / schemas layers | Spec-aligned | MVP |
| Workers | Celery on Redis, same codebase and image as the API, different entrypoint. **PostgreSQL `ingestion_jobs` and `index_snapshots` are the source of truth; Celery is transport only.** Generation-fenced job protocol in §2.8.1. | Spec-aligned; **Approved** — D14 | MVP |
| Database | PostgreSQL with `pgvector`, `pg_trgm`, `citext`; UUIDv7 keys generated in the application, stored in native `uuid` columns; chronological ordering and cursors use `(created_at, id)` | Spec-aligned; keys **Approved** — D20 | MVP |
| Vector search | pgvector HNSW indexes in `chunk_embeddings` keyed by `(chunk_id, embedding_model_id)` | Spec-aligned | MVP |
| Lexical search | Postgres full-text search over a code-aware search document plus `pg_trgm` | Spec-aligned (D15) | MVP |
| Graph | `graph_nodes` / `graph_edges`; recursive CTEs with depth and fan-out limits | Spec-aligned | MVP; Neo4j only if justified |
| LLM gateway | In-process library: `LLMProvider`, `EmbeddingProvider`, `Reranker` interfaces; routing, budgets, retries, structured output, usage accounting, egress policy | Spec-aligned | MVP |
| Embedding runtime | `EmbeddingProvider` with an **in-process local implementation** for development (runs inside the `embed` worker), a deterministic fake for tests/CI, hosted adapters, and an HTTP-server adapter as an **optional later deployment** | **Approved (revised)** — D17 | MVP (in-process, fake); HTTP server [Future] |
| Source ingestion | Git over HTTPS with a repository-scoped, read-only installation token supplied via `GIT_ASKPASS`; REST/GraphQL for metadata; credential model in §5.4.0 | **Approved with conditions** — D2, D25 (§5.4) | MVP |
| Repository authorization | EEIP-managed via projects; admin-only assignment; repository-scoped RLS | **Approved with conditions** — D5; RLS layer Approved — conditional on M5/M6 performance validation (D21) | MVP |
| Authentication | Opaque server-side sessions in httpOnly / Secure / SameSite=Lax cookies; CSRF double-submit; Argon2id; optional GitHub sign-in | Approved — D4 | MVP |
| Observability | OpenTelemetry SDK instrumentation and structured JSON logs from M1. **No collector, Prometheus or Grafana containers** until a milestone needs dashboards (earliest M12). | Spec-aligned | MVP (SDK); stack later |
| Object storage | Not used | — | [Future] |

### 2.5 Deployment topology and infrastructure introduction

**Local development (M1):** six containers (v1.1: the `ingress` container is added by D32-A1). Only `ingress` publishes a port, bound to `127.0.0.1`.

```mermaid
flowchart LR
  subgraph compose["docker-compose.yml — M1"]
    ing[ingress<br/>nginx — trusted client-IP anchor<br/>D32-A1]
    web[web<br/>Next.js]
    api[api<br/>backend image, target=api]
    wrk[worker<br/>backend image, target=worker<br/>consumes sync, embed, maintenance]
    pg[(postgres<br/>pgvector image)]
    redis[(redis / Valkey)]
  end
  browser((browser)) --> ing --> web --> api --> pg
  api --> redis
  wrk --> redis
  wrk --> pg
```

**Networks (D32-A1):** `edge` — ingress (and test clients); `app` — ingress and web only; `internal` (no external connectivity) — web, api and the backing services. The api has no published port and is not attached to `edge` or `app`.

**Infrastructure introduced per milestone:**

| Milestone | Added | Reason |
|---|---|---|
| M1 | postgres (with pgvector), redis (Valkey per P-6), api, worker, web, **ingress (nginx — D32-A1, v1.1)** | Minimum to run the platform; the ingress is required by M1's own client-IP acceptance test (D27 unchanged) |
| M3 | `beat` (Celery scheduler) — starts here and publishes only the periodic webhook-delivery sweep; for this schedule it needs no database access (v1.0, W-3) | Recovery of lost or abandoned webhook deliveries, including revocations (§4.1.1) |
| M4 | No new container: `beat` gains the D40 reconciliation schedules (via the `eeip_scheduler` pool) | Reconciliation of missed webhooks, lease reclamation, GC, unverified holds (R8) |
| M6 | **No new service.** Local embedding model loaded in-process by the worker (optional Python dependency group); model files cached in a volume | Semantic search without an extra service |
| M7 | No new service required. Ollama only if chosen as the local LLM (D8); may run on the host | Local-only mode |
| M12 | OpenTelemetry Collector only if dashboards are required for the demo | Latency/cost reporting |

**Not planned for MVP:** HTTP embedding server, reranker service, object storage, Neo4j, Temporal, Kubernetes, Prometheus/Grafana containers.

**Production shape (documented, not built in MVP):** separate worker pools per queue (`sync`, `embed`, `maintenance`) so they scale and are isolated independently; optional HTTP embedding server if embedding throughput requires GPUs or sharing across workers.

### 2.6 Repository ingestion flow (overview)

1. **Install.** An admin clicks "Connect GitHub" and is sent to the GitHub App installation page. **The UI recommends "Only select repositories"** to limit what EEIP can ever see (§5.3.2). GitHub redirects to `/api/v1/connectors/github/callback?installation_id=…&state=…`; the `state` is a single-use nonce bound to the session and organization. The server confirms the installation with GitHub before recording it, and inserts the `repository_installations` row and its global `installation_routes` row (§3.3.4) **in the same transaction**. How the first discovery is durably handed to a worker is the M3 prerequisite decision **DD-1** (§3.3.4).
2. **Discover.** A `discover` job (on the `sync` queue) first checks the installation with the App JWT, then mints an installation-wide, **metadata-read-only discovery token** (§5.4.0), lists repositories accessible to the installation and stores metadata with status `discovered`. The discovery token has no contents permission and is never used for git. **Amended D36 (v1.0):** a repository present in the listing releases earlier access holds; a selected/ready repository **absent from a successfully completed, complete listing is only a candidate** — it is placed on an access hold and revoked only if repository-level verification confirms it is no longer accessible (§2.8.2, §2.8.6). Every discover job also verifies all repositories of its installation that have unresolved holds. **Nothing is indexed until an admin selects repositories, and no non-admin can see any repository until an admin assigns it to a project.**
3. **Initial index and manual reindex.** Admin selection and manual reindex record a **durable sync request** on the repository row (D39, §2.8.2); a worker materializes it into a `sync` job. The API never creates sync jobs. The `sync` job mints a repository-scoped, read-only token, fetches into an ephemeral `noexec` workspace (§5.4), and runs the pipeline up to the publish gate (§3.2, §4.1). Its target commit is chosen **after its successful claim** (§2.8.1).
4. **Incremental sync.** The API verifies a `push` webhook's HMAC, records the delivery once (delivery-ID idempotency) and enqueues a `process_webhook` worker task (D37, §4.1.1). The worker claims the delivery (generation-fenced, v1.0), routes the event to its organization and upserts the sync job. Jobs for the same repository are coalesced into the pending sync, whose target is chosen when it is claimed (§2.8). **Webhook payloads are hints, never authoritative state (v1.0):** the push only triggers a sync whose target is the remote head read after the claim.
5. **Reconciliation (from M4).** The drift reconciler R2 (D40, §2.8.4) periodically dispatches coalesced sync-job creation for ready repositories; the sync job compares the remote head with `indexed_commit_sha` and exits early if nothing changed, so no GitHub credential is used outside jobs.
6. **Revocation.** **Admin-initiated disconnect or deselection** runs the revocation transaction (§2.8.2) in the API request and takes effect **immediately**: it fences active jobs, sets the repository to `revoked` (or `discovered` for deselection) with `deletion_pending = true`, and creates a `delete_repository` job — all in one transaction. **GitHub-initiated signals** (`installation` deleted, `installation_repositories` removed, `repository` deleted or transferred, or absence from a complete discovery listing) are **hints (v1.0)**: the worker first places a non-destructive **access hold** that makes the repository unreadable (after queue processing latency — D37), then verifies the current state with GitHub. Only an authoritative "not accessible" result runs the revocation transaction; a "present" result releases the hold; an ambiguous result keeps the hold and retries (§2.8.6). From the hold or revocation commit on, retrieval excludes the repository. A `delete_repository` job then hard-deletes content of revoked repositories (target within 24 h, Q3).

### 2.7 Request lifecycle

```mermaid
sequenceDiagram
  autonumber
  participant B as Browser
  participant I as Ingress (nginx)
  participant N as Next.js
  participant A as FastAPI
  participant Z as authz
  participant P as PostgreSQL
  B->>I: POST /api/v1/orgs/{org_id}/search (cookie)
  I->>N: X-Forwarded-For overwritten with socket peer; X-Real-IP/Forwarded removed; ingress marker set (D32-A1, §2.7.1)
  N->>A: forward (same-site); marker validated and removed; forwarding headers kept only if the marker matched
  A->>A: assign/echo X-Correlation-ID
  A->>A: resolve session cookie → user (401 if invalid)
  A->>P: membership(user, org_id)
  alt not a member
    A-->>B: 404 (do not reveal org existence)
  end
  A->>Z: role permission for route
  Z-->>A: allowed / 403
  A->>Z: authorized_repository_ids(user, org) — computed per request, never cached across requests
  A->>P: BEGIN (READ ONLY, REPEATABLE READ for retrieval)
  A->>P: SET LOCAL app.org_id, app.user_id, app.repo_ids
  A->>P: retrieval SQL with repository_id = ANY(:ids) AND status filter
  P-->>A: rows (RLS re-applies org + repo scope from the context set above)
  A->>P: COMMIT
  A-->>B: 200 JSON + X-Correlation-ID + Cache-Control: private, no-store
```

This diagram shows a **read**. For **state-changing** operations the audit event is inserted **inside the same transaction, before `COMMIT`** (D31, §5.6): if the audit insert fails, the change rolls back.

Background jobs carry `organization_id` and the triggering actor. **Jobs re-resolve permissions and repository status when they run.**

#### 2.7.1 Forwarding layer: client IP and streaming (D32 — Approved; client IP amended by D32-A1 — Approved, v1.1)

**Amendment D32-A1 (27 Nov 2026).** P-7 runtime validation showed that Next.js 16 rewrites pass `X-Forwarded-For`, `X-Real-IP` and `Forwarded` verbatim and that Next.js cannot observe the client's socket address. The approved D32 statement "Next.js overwrites forwarded-IP headers with the peer address it actually observes" therefore cannot be implemented. It is replaced by an **EEIP-operated trusted ingress**; the SSE, caching and FastAPI trust-rule parts of D32 are unchanged. Original D32 text: §11.2.

- **Topology:** browser → **ingress (nginx)** → Next.js → FastAPI. Networks: `edge` (ingress), `app` (ingress and Next.js only), `internal` (Next.js, FastAPI and backing services; no external connectivity). Only the ingress publishes a port; FastAPI and Next.js are never reachable directly, in development or production.
- **Ingress — the trust anchor for the client IP:**
  - sets `X-Forwarded-For` to the TCP peer address (`$remote_addr`), **overwriting, never appending**, any client-supplied value;
  - removes `X-Real-IP` and `Forwarded`;
  - sets the **ingress marker** `X-EEIP-Ingress-Token`, **overwriting any client-supplied marker**, and hides it from every response (`proxy_hide_header`), so it is never returned to a browser;
  - streams responses unbuffered (`proxy_buffering off`, HTTP/1.1 upstream, long read timeout) for SSE;
  - the marker value is not written in any configuration file: it is injected at start-up from the secret store (nginx environment template).
- **Ingress marker (secret):** a high-entropy server-side secret (at least 256 random bits), held only by the ingress and Next.js; never committed, never logged (nginx default log formats exclude request headers; application logs must not record it), never sent to a browser, and never accepted from an untrusted source. Rotation uses a two-value acceptance window in Next.js (current and previous), as for the webhook secret (§5.4.4). It is defence in depth: network isolation is the primary control.
- **Next.js — header hygiene only (D19 unchanged; never authorization):** the request proxy file (Next.js 16 `proxy.js`, formerly middleware) always deletes `X-EEIP-Ingress-Token`, `X-Real-IP` and `Forwarded`, and deletes `X-Forwarded-For` unless the marker matches the configured token (constant-time comparison). If the configured token is missing or shorter than 32 bytes, the marker never matches (fail closed): forwarding headers are dropped and FastAPI falls back to the Next.js address.
- **FastAPI trust rule (unchanged in principle):** forwarded headers are honoured only when the immediate peer is a configured trusted proxy — **exactly the Next.js container's fixed internal address** (Uvicorn `--proxy-headers --forwarded-allow-ips=<web address>`); the client IP is the right-most address not belonging to a trusted proxy; otherwise the socket peer address is used. Headers from any other workload are ignored.
- **Local development:** a browser on the developer's host reaches the ingress through Docker's port forwarding and therefore appears as a Docker gateway address — expected. Automated acceptance tests use a client container with a known address on the `edge` network.
- **Production (with Q6):** the ingress role may be filled by, or placed behind, a managed load balancer. If that load balancer **appends** to `X-Forwarded-For`, the ingress must accept real-IP information only from the load balancer's address range (nginx `set_real_ip_from`, `real_ip_header X-Forwarded-For`, `real_ip_recursive on`) before overwriting. Decided with the hosting target; not needed for local MVP development.
- **Use of the IP:** rate limits key primarily on user/session and secondarily on the resolved IP; audit events record the resolved IP.
- **Caching:** authenticated JSON responses carry `Cache-Control: private, no-store`.
- **SSE:** authenticated streams carry `Content-Type: text/event-stream`, `Cache-Control: private, no-store, no-transform` and `X-Accel-Buffering: no`, with a keep-alive comment about every 15 seconds. An **M1 smoke test** verifies incremental delivery through the forwarding layer (ingress → Next.js → FastAPI). If the layer buffers, the MVP uses the existing `stream: false` JSON mode; a pass-through Next.js route handler would be an exception to D19 and requires separate approval.
- **Tests (D32, extended by D32-A1):**

| # | Test | Expected |
|---|---|---|
| IP-1 | Client on `edge` with a known address → ingress | Resolved client IP equals that address |
| IP-2 | Same client sends spoofed `X-Forwarded-For`, `X-Real-IP`, `Forwarded` | Resolved IP unchanged; no spoofed value reaches FastAPI |
| IP-3 | Same client sends a **forged** or empty `X-EEIP-Ingress-Token` | Overwritten by the ingress; resolved IP unchanged; the marker never reaches FastAPI |
| IP-4 | Every response to the client | Contains no `X-EEIP-Ingress-Token` |
| IP-5 | Client → Next.js or FastAPI directly (by name and by IP); host → FastAPI or Next.js ports | Unreachable |
| IP-6 | Workload on `app` bypassing the ingress → Next.js with spoofed `X-Forwarded-For`, with no marker and with a wrong marker of the correct length | Forwarding headers dropped; resolved IP is the Next.js address, never the injected value |
| IP-7 | Workload on `internal` → FastAPI with spoofed forwarding headers | Headers ignored; resolved IP is that workload's own address |
| IP-8 | Search the ingress, Next.js and FastAPI logs for the marker value | Zero occurrences |
| IP-9 | Next.js started with a missing or too-short configured token | Fail closed: forwarding headers dropped |
| IP-10 | Marker rotation | Current and previous tokens accepted during the window; afterwards only the current one |
| IP-11 | SSE through ingress → Next.js → FastAPI | Events arrive incrementally with the headers above |
| IP-12 | Cookies and CSRF header through the ingress | Forwarded unchanged |
| IP-13 | From M2: audit events and rate-limit keys | Use the resolved client IP |

Authenticated responses carry the cache headers above. IP-1 to IP-9, IP-11 and IP-12 passed in the pre-M1 spike (26–27 Nov 2026; evidence in `docs/TECH_DECISIONS.md`); IP-10 and IP-13 are first executed in M1 and M2 respectively.

### 2.8 Job lifecycle and concurrency

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running: atomic claim (lease_generation + 1)
  retry_wait --> running: atomic claim once next_attempt_at reached
  running --> succeeded: publish passes fencing check
  running --> retry_wait: transient error, or lease expired (reconciler bumps generation), no pending sibling
  running --> failed: permanent error or max_attempts
  running --> cancelled: repo revoked / deselected, or superseded by a pending sibling (D14-A2)
  queued --> cancelled
  succeeded --> [*]
  failed --> [*]
  cancelled --> [*]
```

- **Idempotency:** unique `idempotency_key`; enqueueing the same key returns the existing job. All writes are upserts on stable keys.
- **Coalescing:** at most one pending sync per repository (partial unique index, §2.8.1); a new push updates that job's `target_commit_sha` instead of creating another job. v0.2's `superseded` job state and per-repository advisory lock are replaced by this protocol.
- **Discover coalescing (D35-A1, v1.0):** at most one pending and one running `discover` job per installation. Every creator path (initial discovery after installation, `installation_repositories.added` webhook, compensation TX-H, R8, admin refresh) inserts as `eeip_worker` and uses the same statement — `INSERT … ON CONFLICT DO NOTHING` with a per-request `idempotency_key` — so a request either creates the pending job or is absorbed by it; it never updates an existing row. A discover job has no payload or mode: every run does the full work (installation check, complete listing, verification of all held repositories), capturing its inputs when it runs, not when it was requested. A request that arrives while a discovery is running creates the follow-up pending job.
- **Optimistic publish:** the publish transaction checks that `repositories.indexed_commit_sha` still equals the job's `base_commit_sha`; otherwise the job re-diffs.
- **Rate limits:** GitHub rate-limit responses set `next_attempt_at` from reset headers instead of consuming retries.

#### 2.8.1 Generation-fenced job protocol (D14 — Approved, including the clock rule)

Every claim increments a per-job `lease_generation`. A worker may heartbeat or publish only while its generation is still current. **All lease arithmetic and comparisons use the database clock via `clock_timestamp()`** (the actual current time). `now()` returns the transaction start time and is used only for row timestamps such as `created_at`/`updated_at`.

1. **Enqueue:** insert or update the job row, commit, **then** send a Celery message carrying only **`(organization_id, job_id)`** (G1, v0.9). The worker sets `app.org_id` from the message and claims under organization RLS; a mismatched pair matches zero rows and the message is dropped and logged as a security event. Messages are routing hints, never authorization (§2.8.5).
2. **Claim:** `UPDATE ingestion_jobs SET status = 'running', lease_generation = lease_generation + 1, lease_owner = :worker, lease_expires_at = clock_timestamp() + :lease, heartbeat_at = clock_timestamp() WHERE id = :id AND status IN ('queued','retry_wait') AND (next_attempt_at IS NULL OR next_attempt_at <= clock_timestamp()) RETURNING lease_generation`. If no row returns, or the running-sync unique index rejects the update, the message is dropped and the job stays as it is.
   - **Claim conflict handling (D35-A1, v1.0 — exact protocol):** the claim is its own transaction (`BEGIN; SET LOCAL app.org_id; UPDATE … RETURNING …; COMMIT`) with nothing else in it and **no savepoint**. A unique violation aborts it and the worker issues `ROLLBACK`, so the generation increment, status, owner and lease are all discarded and the row is unchanged. The worker identifies the **expected** conflict only by SQLSTATE `23505` **and** a constraint name equal to `ingestion_jobs_sync_running_uq` or `ingestion_jobs_discover_running_uq` (names fixed by migration and checked by the schema guard); it logs `claim_deferred_running_sibling` and drops the message. Any other unique violation is logged as an error with the constraint name and alerted; the message is dropped and the job is unchanged. In both cases R1 re-enqueues the still-queued job after its `enqueued_at` threshold, and the completion hint (below) enqueues it as soon as the running sibling ends. A unique violation is never treated as recoverable inside the transaction.
   - **Sync target chosen after claim (D39):** a `sync` job's target commit is the remote head read **after its successful claim**, in the attempt holding the current generation — not when the job was created, coalesced or enqueued. `target_commit_sha` written by webhook coalescing is only a lower bound and diagnostic hint. Every retry (`retry_wait` → claim) re-reads the head and re-diffs from `indexed_commit_sha`. Consequently, **any sync run claimed after a request committed satisfies that request**.
   - **Completion hint:** when a `sync` job reaches any terminal state, the completing worker enqueues the repository's pending `sync` job (if any) after commit, so a follow-up sync starts promptly; R1 (§2.8.4) is the backstop. **D35-A1 (v1.0):** the same hint applies to `discover` jobs — the completing worker enqueues the installation's pending `discover` job, if any, after commit.
3. **Heartbeat** (D14 correction A, v0.7). Issued on a **separate database connection** from the worker's write transactions:

   ```sql
   SET LOCAL lock_timeout = :heartbeat_lock_timeout;        -- e.g. 1 s
   SET LOCAL statement_timeout = :heartbeat_statement_timeout; -- e.g. 2 s
   UPDATE ingestion_jobs
   SET    lease_expires_at = clock_timestamp() + :lease,
          heartbeat_at     = clock_timestamp()
   WHERE  id = :id
     AND  lease_generation = :my_gen
     AND  status = 'running'
     AND  lease_expires_at > clock_timestamp();
   ```

   - **Zero rows updated → the worker stops immediately** and does not write, publish or complete. An expired lease can never be revived, even before the reconciler reclaims it.
   - A heartbeat that hits its lock or statement timeout (for example behind the worker's own fenced write transaction, §2.8.2) is **not** a failure: it is retried at the next tick. It never waits indefinitely.
   - **Timing rules:** heartbeat interval ≤ **one third** of the lease; maximum fenced-write-transaction duration (§2.8.2) well below the heartbeat interval, so a renewal can always succeed before expiry. Proposed starting values: lease 5 min, heartbeat 60 s, maximum write transaction 10 s (tuned in M4).
4. **Reconciler** (beat, about every 60 s): running jobs with `lease_expires_at <= clock_timestamp()` move to `retry_wait` (or `failed` at max attempts) **and have `lease_generation` incremented**, fencing the stale holder immediately; queued jobs whose `enqueued_at` is older than a threshold are re-enqueued. Its updates run with a bounded `lock_timeout` (longer than the maximum fenced-write-transaction duration); a timed-out row is retried at the next run. Heartbeat (`>`) and reconciler (`<=`) conditions are complementary: at any instant a lease is either renewable or reclaimable, never both.

   **Superseded on reclaim (D14-A2 — Approved, v1.0).** Moving a `running` job back to `retry_wait` would violate the **pending** partial unique index if a pending sibling (`queued`/`retry_wait`) already exists for the same repository (`sync`) or installation (`discover`), leaving the expired job stuck. The reclaim — and a worker's own fenced running → retry transition — therefore uses:

   ```sql
   UPDATE ingestion_jobs j
   SET    lease_generation = j.lease_generation + 1,
          lease_owner = NULL, lease_expires_at = NULL,
          status = CASE
            WHEN j.attempts >= j.max_attempts THEN 'failed'
            WHEN EXISTS (SELECT 1 FROM ingestion_jobs p
                         WHERE p.organization_id = j.organization_id
                           AND p.job_type = j.job_type
                           AND p.status IN ('queued','retry_wait')
                           AND (   (j.job_type = 'sync'     AND p.repository_id   = j.repository_id)
                                OR (j.job_type = 'discover' AND p.installation_id = j.installation_id)))
              THEN 'cancelled'                       -- error_code = 'superseded_by_pending'
            ELSE 'retry_wait' END,
          error_code  = CASE WHEN <cancelled branch> THEN 'superseded_by_pending' ELSE j.error_code END,
          finished_at = CASE WHEN <failed or cancelled branch> THEN clock_timestamp() END
   WHERE  j.organization_id = :org AND j.id = :id
     AND  j.status = 'running' AND j.lease_expires_at <= clock_timestamp();
   ```

   - **Why cancelling is correct:** a pending `sync` satisfies every earlier request because its target is chosen after its own claim (D39); a pending `discover` does the full work with inputs captured when it runs. `delete_repository` (single active index) and `embed` (no uniqueness) are unaffected.
   - **Remaining race:** if a sibling insert commits between the `EXISTS` evaluation and the index check, the statement fails with `23505` on the pending index, the transaction rolls back with nothing changed, and the reconciler retries the row on its next run, where the sibling is visible and the `cancelled` branch applies. Correctness never depends on catching the error inside a transaction. If the race hits a fenced completion transaction that also carries other writes, the whole transaction rolls back; the job is reclaimed after lease expiry and the pending sibling redoes the work.
5. **Publish (fencing):**
   1. Begin the publish transaction with a bounded `lock_timeout` (a few seconds); on timeout, roll back and retry.
   2. Acquire locks in fixed order: `SELECT … FROM ingestion_jobs WHERE id = :id FOR UPDATE`, then `SELECT … FROM repositories WHERE id = :repo FOR UPDATE`.
   3. **Only after both locks are held**, verify in one statement: `lease_generation = :my_gen`, `status = 'running'`, **`lease_expires_at > clock_timestamp()`**, repository status in the allowed set with `deletion_pending = false` (§2.8.2), and `indexed_commit_sha = :base_commit_sha`. Any failure → roll back.
   4. Switch the snapshot (§3.2.3), mark the job `succeeded`, commit.

   Once the publisher holds the job row lock, the reconciler cannot reclaim the job: its update blocks until the publish commits, and on re-evaluation under READ COMMITTED the row is no longer `running`.
6. **Pre-publish and intermediate writes** of every job type are **fenced write transactions** (§2.8.2): a stale worker commits nothing after it has been fenced out. Sync pre-publish rows are additionally inactive and blob-keyed, so they stay invisible until the fenced publish.
7. **Partial unique indexes** on `ingestion_jobs`: `(repository_id) WHERE job_type = 'sync' AND status IN ('queued','retry_wait')` (at most one pending sync), `(repository_id) WHERE job_type = 'sync' AND status = 'running'` (at most one running sync, `ingestion_jobs_sync_running_uq`), the two discovery indexes of D35-A1 — `(installation_id) WHERE job_type = 'discover' AND status IN ('queued','retry_wait')` and `(installation_id) WHERE job_type = 'discover' AND status = 'running'` (`ingestion_jobs_discover_running_uq`) — and the deletion index of D35 (§3.3.4).
8. **Celery settings:** late acknowledgement; results ignored for job tasks; visibility timeout above the maximum job duration. Correctness never depends on the visibility timeout because of step 2.
9. **Tests:**

| Test | Expected |
|---|---|
| Duplicate Celery delivery of one job | Runs once |
| Worker killed mid-job | Lease expires; reconciler reclaims (generation + 1); job completes on another worker |
| Lease expires while the publisher waits for a lock (another connection holds the repository row past the lease) | After acquiring locks, the `clock_timestamp()` check fails; rollback; active snapshot unchanged; job not `succeeded` |
| Negative control: same sequence against a test-only variant checking `now()` | Variant incorrectly passes — demonstrates the test detects the issue |
| Reconciler runs while the publisher holds the job lock after passing verification | Reconciler blocks; publish commits; reconciler does not reclaim; generation unchanged |
| Reconciler reclaims first (generation 2), then the old worker publishes | Generation check fails; rollback |
| Publisher exceeds `lock_timeout` | Clean rollback; job retried; no partial publish |
| Two pushes in quick succession | One pending job, target updated to the newest SHA; one sync |
| Expired-but-unreclaimed worker heartbeats | Heartbeat succeeds only while generation is current **and** the lease is unexpired; otherwise it updates zero rows and the worker stops |
| **Expired worker cannot revive its lease** (reconciler disabled; test lease about 2 s) | Worker pauses past expiry, then heartbeats: zero rows; `lease_expires_at` still in the past; generation unchanged; a following publish fails the expiry check; enabling the reconciler then moves the job to `retry_wait` with generation + 1 |
| Heartbeat and reconciler race at expiry (coordinated with a third connection holding the row lock) | Either order: no revival; reconciler reclaims; heartbeat updates zero rows |
| Healthy heartbeat before expiry | One row updated; lease extended; generation unchanged |
| Heartbeat behind the worker's own fenced write transaction | Heartbeat times out (`lock_timeout`) without error escalation and succeeds at the next tick; lease never expires for a healthy worker |
| **C-1 (D35-A1):** claim a queued `discover` while another discover for the installation is running | `23505` on `ingestion_jobs_discover_running_uq` → full rollback; the queued row is unchanged (`lease_generation` unchanged); message dropped; `claim_deferred_running_sibling` logged |
| **C-2:** injected `23505` on any other constraint during a claim | Rollback; error log and alert; job unchanged; R1 re-enqueues it later |
| **C-3:** running discover or sync completes | Completion hint enqueues the pending sibling; its claim succeeds |
| **C-4 (D14-A2):** lease expires while a pending sibling exists (`sync` and `discover`) | Reclaim → `cancelled` with `superseded_by_pending`, generation + 1; stale holder fenced; pending sibling then claims |
| **C-5:** lease expires with no sibling | `retry_wait` (unchanged behaviour) |
| **C-6:** barrier — sibling insert commits between the reclaim's `EXISTS` and its index check | Reclaim gets `23505` → rollback; next reconciler run → `cancelled`; never stuck |
| **C-7:** static check | No `SAVEPOINT` in claim, reclaim or completion code paths |

#### 2.8.2 Fenced writes and side-effect safety (D14 correction B — Approved, v0.7)

A conditional completion update cannot undo work a stale worker already committed. EEIP therefore prevents stale work from committing at all.

**B1 — Fenced write transactions.** Every transaction in which a job commits durable database writes begins with:

```sql
SET LOCAL lock_timeout        = :write_lock_timeout;        -- e.g. 2 s
SET LOCAL statement_timeout   = :write_statement_timeout;   -- e.g. 10 s
-- (role-level idle_in_transaction_session_timeout, e.g. 15 s, ends abandoned transactions)

SELECT 1 FROM ingestion_jobs
WHERE  id = :job_id AND lease_generation = :my_gen AND status = 'running'
  AND  lease_expires_at > clock_timestamp()
FOR SHARE;                      -- FOR UPDATE in publish/completion transactions
-- repository-scoped jobs, same transaction, AFTER the job row:
SELECT 1 FROM repositories
WHERE  id = :repo_id AND <repository condition for the job type, table below>
FOR SHARE;                      -- FOR UPDATE at sync publish
-- zero rows from either → ROLLBACK; the worker stops
```

- **Why it is sufficient:** the reconciler's reclaim and the revocation transaction must update the job row; a `FOR SHARE` lock held by an in-flight write makes them wait (bounded by their own `lock_timeout`) until that write commits. After the reclaim, the stale generation fails the check. Writes of generation *g* therefore always finish before generation *g + 1* starts, and **a stale worker commits nothing after it has been fenced out**.
- **Strict duration:** each fenced write transaction must complete within the maximum write-transaction duration (§2.8.1 step 3); larger work is split into batches. `lock_timeout` and `statement_timeout` are set per transaction; `idle_in_transaction_session_timeout` is set for the worker role so an abandoned transaction cannot hold locks.

**B2 — Fenced completion.** Marking any job `succeeded` happens in a fenced transaction holding `FOR UPDATE` on the job row with the same three conditions (generation, `running`, unexpired lease). For `sync` this is the approved publish transaction (§2.8.1 step 5); for other job types it is the final write transaction. Rolling back a failed completion is safe because every earlier write was itself fenced.

**B3 — Global lock order: job rows before repository rows.** Applies to worker writes, publish, completion, and the revocation/deselection transaction below. **Extended in v1.0 (A1, A4):** `webhook_deliveries` row (when present) → `ingestion_jobs` rows → `repositories` rows → `repository_access_holds` inserts → audit insert. Delivery rows are locked only by webhook processing, the delivery sweep, compensation and operator replay, never after a job or repository row. Ledger rows are insert-only and never locked by readers. Transactions that lock several job or repository rows lock them in `id` order.

**B4 — External side effects** (provider calls, GitHub calls, local files) cannot be rolled back; each is idempotent or bounded, as listed per job type. **Provider usage accounting** is never fenced, so every billable call is recorded (below).

**Per-job-type safety rules:**

| Job type | Writes and external side effects | Committed before completion? | Repository condition in B1 | Protection against stale or conflicting results |
|---|---|---|---|---|
| `discover` | Upsert `repositories` metadata (new rows `discovered`); release access holds for repositories present in the listing; place holds on absence candidates and revoke only verified candidates (amended D36, v1.0); verify every held repository of the installation (§2.8.6); system audit events. External: App-JWT installation check; discovery-token mint/revoke; read-only listing calls; verification-token mints (§5.4.0) | **No** — all writes and completion in **one** fenced transaction (completion `UPDATE` repeats every D14 predicate and asserts exactly one row) | — (installation-scoped; rows with `deletion_pending = true` are never modified) | Stale transaction fails fencing, so nothing commits. Observed-at guard (below) prevents an older observation overwriting a newer one; hold generations prevent an older verification acting on a newer hint (§2.8.6) |
| `sync` | Pre-publish: `index_snapshots` (building), inactive `file_versions` (sets `last_touched_at`), `code_chunks`, `symbols`, `file_imports`, graph rows tied to inactive versions, `commits`/`commit_files`. Publish: activation. External: sync-token mint/refresh/revoke, git fetch, local workspace | **Yes**, in fenced batches | `status IN ('selected','indexing','ready') AND deletion_pending = false` | Fenced batches; natural-key upserts (idempotent); rows invisible until the fenced publish (plus tree verification) |
| `embed` | Upsert `chunk_embeddings` keyed by `(chunk_id, embedding_model_id)`; recompute `index_snapshots.embedding_status`. External: embedding-provider calls (cost, possible egress) | **Yes**, in fenced batches | `status IN ('indexing','ready') AND deletion_pending = false` | Fenced batches; vectors deterministic per model and labelled with the model actually used; `embedding_status` recomputed from actual coverage (never incremented); egress check repeated per batch |
| `delete_repository` | Hard-delete all content rows of the repository (active and inactive file versions with cascades, snapshots, commits, CODEOWNERS rules, secret findings, summaries, repository-scoped graph nodes); finally set status (`revoked` → `deleted`; deselect stays `discovered`) and clear `deletion_pending` | **Yes**, in fenced batches | `deletion_pending = true` | Deletes are idempotent and only remove data; selection, discovery, sync and embed are blocked while `deletion_pending = true`, so no new content can be created meanwhile; completion clears the flag in a fenced transaction |

**B1 failure semantics (v0.9):** if the **job-row** check fails (generation changed, not `running`, lease expired), the worker stops without changing the job (it was reclaimed or cancelled). If the **repository** check fails (revoked, deselected, `deletion_pending`), the job is moved to **`cancelled`** in a separate fenced completion transaction — never to `retry_wait` — because retrying cannot succeed. This covers a sync job created in the race where revocation commits between a materializer's eligibility read and its insert (§2.8.3, T6).

**Provider usage accounting (B4).** For every billable provider call (embedding, LLM, reranker — in workers **and** in the API):

1. Before the call, insert a `model_usage_events` row with a new, stable `provider_call_id` and `status = 'started'` in its **own** short transaction (not fenced).
2. Make the provider call.
3. Update the same row (by `provider_call_id`) with actual usage and `status = 'completed'` or `'failed'`. Retries of this step reuse the same `provider_call_id`, so a call is never counted twice.
4. A reconciler marks rows left in `started` beyond a threshold as `unknown_outcome` with an estimated token count derived from the request size, so a call made by a worker that crashed or was fenced is still accounted for.

Calls made by stale workers are therefore recorded, even though their results are rejected. Budget checks count `started`, `completed`, `failed` (where billable) and `unknown_outcome` rows.

**Revocation / deselection transaction** (B3 order: jobs, then repository):

```sql
BEGIN;
SET LOCAL lock_timeout = :revoke_lock_timeout;  -- longer than the maximum fenced-write duration
-- 1. job rows first: cancel and fence active work
UPDATE ingestion_jobs
SET    status = 'cancelled', lease_generation = lease_generation + 1, finished_at = clock_timestamp()
WHERE  repository_id = :repo AND job_type IN ('sync','embed')
  AND  status IN ('queued','retry_wait','running');
-- 2. repository row
UPDATE repositories
SET    status = :new_status,                 -- 'revoked' or 'discovered' (deselect)
       deletion_pending = true
WHERE  id = :repo;
-- 3. deletion job (idempotent: one active deletion per repository, §3.3.4)
--    idempotency_key is unique PER REVOCATION EVENT (e.g. 'delete:' || :repo || ':' || :revocation_event_id),
--    never per repository: idempotency_key is unique across job history, so a per-repository key would make
--    a later revocation of the same repository silently insert nothing (D38 correction C3)
INSERT INTO ingestion_jobs (organization_id, repository_id, job_type, status, idempotency_key, …)
VALUES (:org, :repo, 'delete_repository', 'queued', :revocation_event_key, …)
ON CONFLICT DO NOTHING;
-- 4. audit event in the same transaction (D31)
COMMIT;   -- then enqueue (§2.8.1 step 1)
```

Step 1 waits for any in-flight fenced write to commit (bounded); afterwards those workers fail B1. The transaction runs in the API for admin-initiated disconnect/deselect and in the `process_webhook` or `discover` worker for GitHub-initiated revocation. **In workers (v1.0, A4/A5)** it runs only after a verification returned `NOT_ACCESSIBLE` or `INSTALLATION_GONE`, inside the fenced decision transaction of §2.8.6, and its repository `UPDATE` additionally requires `hold_generation = :vg`, `installation_id = :vinst` and `(metadata_observed_at IS NULL OR metadata_observed_at < :vs)`, and sets `hold_resolved_generation = :vg` and `metadata_observed_at = :vs`. If the guard fails, no revocation step is written and the outcome is recorded as `superseded`. The webhook deletion key is per revocation event (C3), e.g. `'delete:' || :repo || ':wh:' || :delivery_id`.

**In the API (D38, v0.8):** steps 1–3 run under the management-purpose role `eeip_lifecycle` with `app.repo_management_ids` (§3.8.3.1), so they succeed **synchronously for repositories in every lifecycle state** (`discovered`, `selected`, `indexing`, `ready`, `error`) without widening content authorization; step 4 (audit) runs as `eeip_api` in the same transaction. **In workers**, the transaction runs as `eeip_worker` under organization RLS, unchanged.

**Lock order when one transaction touches several repositories (B3):** job rows for **all** affected repositories are locked first, then repository rows. Concretely, a `discover` transaction runs: (1) its own job row (`FOR UPDATE`, fencing); (2) for repositories to be revoked, their active job rows, then those repository rows; (3) metadata upserts for present repositories (repository rows only; no job rows are locked after this point). An installation-wide revocation in `process_webhook` likewise locks all affected job rows before any repository row.

**`deletion_pending` guards (all must hold):**

| Operation | Guard |
|---|---|
| Admin selection | `UPDATE repositories SET status = 'selected' WHERE id = :repo AND status = 'discovered' AND deletion_pending = false` — zero rows → HTTP 409 "deletion in progress" |
| Discovery upsert | `ON CONFLICT … DO UPDATE … WHERE repositories.deletion_pending = false AND <observed-at guard>` |
| Sync / embed writes and publish | B1 repository condition includes `deletion_pending = false` |
| Sync / embed job creation | Job upserts for a repository with `deletion_pending = true` are skipped; API sync requests (D39) return 409; materialization drops requests for ineligible repositories. If a job is still created in a race, B1 cancels it |
| Deletion batches and completion | B1 repository condition `deletion_pending = true`; completion clears it |

**Observed-at guard (pull observations).** Before its first GitHub call, the discovery job reads `:listing_started_at := clock_timestamp()`. **Amended in v1.0 (A5):** `metadata_observed_at` is written **only by pull observations** — a discovery listing, a webhook-triggered verification read, or a metadata fetch — and always set to that observation's **start** time read from the database clock before its first GitHub call. Webhook payload values are never written as repository state, and processing time is never used as an observation time (v0.9 stamped `clock_timestamp()` at webhook processing, which let a late, stale webhook look newer than an earlier listing). Discovery may update or revoke a repository only if:

```sql
repositories.metadata_observed_at IS NULL            -- never observed: discovery may write
OR repositories.metadata_observed_at < :listing_started_at
```

A row observed by a pull observation that started after the listing started is left unchanged, so newer GitHub evidence is never overwritten by an older listing. Every successful discovery write sets `metadata_observed_at = :listing_started_at`. Repository metadata events (`repository` edited, renamed, visibility) fetch the current metadata from GitHub and apply it under the same guard with the fetch's start time; a visibility change to private is still audited and flagged (I5).

**Discovery reconciliation (D36 — amended in v1.0, A5).** A discover job runs in this order:

1. **Installation check** with the App JWT (§2.8.6, W-15r). `INSTALLATION_GONE` → hold and verify-then-revoke every repository of the installation through the generation-fenced path; `SUSPENDED` → approved D37 suspension handling (holds already placed persist, S-1); `UNKNOWN` → no listing-based action, job retried.
2. **Capture** `hold_generation` and `installation_id` for every repository of the installation, and `:listing_started_at`, before the first page request.
3. **Complete listing** (every page fetched successfully; any error, timeout, rate limit or truncation means **no hold and no revocation**, fail closed as approved).
4. **Presence is authoritative:** a repository present on any page has its holds released up to the generation captured in step 2 (guarded release, §2.8.6), and its metadata is updated under the observed-at guard.
5. **Absence is a candidate only:** a selected/ready repository absent from a complete listing gets an access hold (ledger source `discover:<job_id>`), then repository-level verification (§2.8.6). It is revoked through the revocation transaction **only** on `NOT_ACCESSIBLE`, with the generation, installation and observed-at guards; `UNKNOWN` leaves the hold in place.
6. **Held repositories:** every repository of the installation with an unresolved hold (captured in step 2) is verified the same way, whatever caused the request (D35-A1, R8).
7. All decisions, holds, audit events and completion commit in the single fenced transaction (lock order: own job → affected `sync`/`embed` job rows → repositories → ledger → audit; rows in `id` order); the completion `UPDATE` repeats every D14 predicate (`organization_id`, `id`, `job_type`, `lease_generation`, `status = 'running'`, `lease_expires_at > clock_timestamp()`) and asserts exactly one row. If some repositories are `UNKNOWN`, the decided ones commit and the job moves to `retry_wait` (D14-A2 rule applies).

GitHub's paginated listings are **not atomic snapshots**: repositories added or removed while pages are fetched can be missed or duplicated. Because absence only produces a hold plus repository-level verification, a pagination miss causes at most a short read hold, never a false revocation or deletion. A hold on a candidate blocks reads as fast as the v0.9 direct revocation did.

**GC of inactive file versions (maintenance task).** Every sync upsert of a file version and the publish deactivation set `file_versions.last_touched_at = clock_timestamp()`. GC deletes in batches only:

```sql
DELETE FROM file_versions
WHERE  id IN (SELECT id FROM file_versions
              WHERE  is_active = false
                AND  last_touched_at < clock_timestamp() - :grace   -- 7 days ≫ maximum job duration
              LIMIT  :batch)
  AND  is_active = false                                -- re-checked on the locked row
  AND  last_touched_at < clock_timestamp() - :grace;
```

A concurrent reuse either refreshes `last_touched_at` first (GC's re-evaluated condition then skips the row) or, if GC deletes first, the sync upsert recreates the row and rewrites its chunks in the same fenced batch.

**Durable sync requests (D39 — Approved, v0.9).** Admin selection (first index) and manual reindex do not create jobs in the API. They record a request on the repository row; a worker materializes it.

- **Identity:** two monotonic counters on `repositories` — `sync_request_generation` (incremented by each request) and `sync_handled_generation` (highest request generation **materialized**). A request is outstanding iff `sync_request_generation > sync_handled_generation`. Increments serialize on the repository row lock, so generations are strictly increasing per repository; no timestamps are used for identity (`sync_requested_at` is informational, for age and alerting).
- **Meaning:** `sync_handled_generation` means the request has been **materialized into a job** (a covering pending job existed or was created), or dropped because the repository became ineligible. It does **not** mean indexing succeeded; success is shown by the job reaching `succeeded` and the snapshot being published.

**Request transaction** (API, `eeip_api`; `repositories` is under organization-level RLS only):

```sql
BEGIN;
UPDATE repositories
SET    status = CASE WHEN :is_selection THEN 'selected' ELSE status END,
       sync_request_generation = sync_request_generation + 1,
       sync_requested_at = clock_timestamp()
WHERE  id = :repo
  AND  deletion_pending = false
  AND  status IN (<allowed>)        -- selection: 'discovered'; reindex: 'ready','error','indexing'
RETURNING sync_request_generation;  -- zero rows → 409
INSERT INTO audit_events (…);       -- same transaction (D31)
COMMIT;
-- after commit: enqueue materialize_sync_request(organization_id, repository_id) — a hint only
```

**Materialization transaction** (worker, `eeip_worker`, organization scope; B3 order — job rows before repository rows):

```sql
BEGIN;                               -- app.org_id from the message, re-validated by RLS
SELECT sync_request_generation AS g, sync_handled_generation AS h, status, deletion_pending
FROM   repositories WHERE id = :repo;                      -- plain read, no lock
-- g <= h → COMMIT (nothing outstanding)
-- eligible (deletion_pending = false AND status IN ('selected','indexing','ready','error')):
INSERT INTO ingestion_jobs (id, organization_id, repository_id, job_type, status, idempotency_key, …)
VALUES (:new_id, :org, :repo, 'sync', 'queued', 'sync-request:' || :repo || ':' || :g, …)
ON CONFLICT DO NOTHING;              -- an existing PENDING sync (or a job for the same g) already covers g
UPDATE repositories
SET    sync_handled_generation = GREATEST(sync_handled_generation, :g)
WHERE  id = :repo;                   -- ineligible: only this statement (request dropped)
COMMIT;
-- after commit: enqueue the pending sync job (organization_id, job_id)
```

- **Why no request is lost:** a request *g* is satisfied by any sync run **claimed after *g* committed** (target chosen after claim, §2.8.1). The pending-sync and running-sync unique indexes are separate, so:
  - **pending sync exists** → the insert conflicts and creates nothing; that job has not been claimed yet and will cover *g*;
  - **only a running sync exists** → the insert succeeds and creates a **follow-up** `queued` sync; the running job publishes its own target; the follow-up cannot be claimed until the running job ends (running-sync index), then runs via the completion hint or R1.
- `GREATEST` means an older materializer can never lower `sync_handled_generation`; a newer request stays outstanding.
- **Recovery:** if the hint is lost or no worker is available, reconciler **R4** (§2.8.4) finds outstanding requests and dispatches materialization. The request survives in PostgreSQL until materialized.

**Scheduled tasks** (lease reconciler, drift and embedding reconciliation, sync-request reconciler, unverified-hold reconciler R8, webhook-delivery sweep, installation cleanup, hold-ledger retention, GC, retention, organization purge, workspace sweeper, usage reconciler) are not job rows; their writes are conditional or idempotent and run with bounded timeouts. Cross-tenant discovery and dispatch follow D40 (§2.8.4).

#### 2.8.3 Lifecycle race tests (D14 correction B)

| Test | Expected |
|---|---|
| Stale sync worker (reclaimed) attempts a pre-publish batch | B1 fails; nothing committed |
| Stale embed worker attempts to write vectors after reclaim | B1 fails; nothing committed; its provider call is still recorded in `model_usage_events` (`started` → `completed`/`unknown_outcome`) |
| Stale discover worker commits after reclaim | Single transaction fails fencing; no repository rows changed |
| Stale non-sync job tries to mark itself `succeeded` | B2 fails; rollback |
| Revocation while a sync batch is in flight | Revocation waits for the batch, then fences the job; the next batch fails B1; no rows created after revocation; deletion removes all rows |
| Deselect then immediate re-select | Re-select returns 409 while `deletion_pending = true`; succeeds after deletion completes |
| Discovery during pending deletion | Discovery leaves the repository row unchanged |
| Sync/embed job creation during pending deletion | Skipped |
| Stale deletion worker after reclaim | B1 fails; deletion resumes under the new generation; no content of a re-selected repository is ever deleted (re-selection is blocked until completion) |
| Discovery listing that started before a newer pull observation (verification read or metadata fetch) was applied | Observed-at guard leaves the newer observation unchanged; no revocation |
| Discovery with `metadata_observed_at IS NULL` | Discovery writes normally |
| Partial or failed discovery listing (error on page *n*) | No repository held or revoked |
| Pagination drift drops a present repository from a complete listing (v1.0) | Hold placed; verification `PRESENT` → released; no revocation or deletion |
| Repository genuinely absent from a complete listing (v1.0) | Hold placed; verification `NOT_ACCESSIBLE` → revoked; deletion job created |
| Stale webhook metadata event processed late (v1.0) | Current metadata fetched; payload never written; a newer observation is never overwritten |
| GC vs reuse: sync upsert refreshes `last_touched_at` before GC | GC skips the row |
| GC vs reuse: GC deletes first | Sync upsert recreates the row and its chunks; publish passes tree verification |
| Usage recording retried | One `model_usage_events` row per `provider_call_id` |
| Worker crashes between provider call and usage update | Usage reconciler marks the row `unknown_outcome` with an estimate |
| Fenced write exceeds `statement_timeout` | Rolled back; job retried; lease unaffected for a healthy worker |
| Admin revocation (management scope, D38) while a sync batch is in flight | Revocation's job `UPDATE` waits for the batch (bounded `lock_timeout`), then cancels and fences the job (generation + 1); the next batch and the publish fail B1; B3 order respected (job rows before repository rows) |
| Admin revocation while a heartbeat and the reconciler run | No deadlock; heartbeat updates zero rows after cancellation; reconciler ignores the cancelled job |
| Admin revocation exceeds `lock_timeout` behind a worker transaction | Whole transaction rolls back (no partial revocation, no audit row); API returns a retryable error |

**Durable sync request tests (D39):**

| Test | Expected |
|---|---|
| T1: request while a sync is running | Follow-up `queued` sync created; the running job publishes its own target; the follow-up is claimed after it ends and starts after the request |
| T2: request while a pending sync exists | No new job; the pending job covers the request; `sync_handled_generation` = g |
| T3: pending job claimed during materialization | At most one redundant follow-up; no request lost |
| T4: two concurrent requests, overlapping materializers | `sync_handled_generation` ends at the higher generation and never decreases; one pending sync |
| Same generation materialized twice | Idempotency-key conflict; one job |
| T5: hint lost or worker down | R4 materializes within its cycle; request never lost |
| T6: revocation commits between the materializer's eligibility read and insert | Job created but cancelled at its first fenced batch (B1 repository failure → `cancelled`); nothing written; deletion completes |
| Request on a repository with `deletion_pending = true` or in a disallowed status | API returns 409; generation unchanged |
| Older materializer raises `handled` after a newer request | `GREATEST` keeps the newer value; newer request still outstanding |
| `sync_handled_generation > sync_request_generation` attempted | Rejected by `sync_generation_order` |
| Completion hint after a sync finishes | Pending follow-up enqueued after commit |
| Follow-up claim while the first sync still runs | Running-index conflict; message dropped; job stays `queued`; claimed later |
| Health view during each phase | Shows "request pending materialization", then "sync queued/running", then "last sync succeeded/failed" (§6.2) |

#### 2.8.4 Cross-tenant reconcilers (D40 — Approved, v0.9)

**Principle:** `eeip_maintenance` only **discovers** candidate identifiers across organizations. Every tenant-scoped business change happens in an `eeip_worker` task under organization RLS that re-checks current eligibility. **A frozen candidate list is a discovery snapshot, never authorization.** No `SECURITY DEFINER` function and no `BYPASSRLS` are used.

**Reconcilers:**

| Reconciler | Source | Predicate (eligibility) | Worker resolution |
|---|---|---|---|
| R1 lease and lost-message | `ingestion_jobs` | (`status = 'running' AND lease_expires_at <= clock_timestamp()`) OR (`status IN ('queued','retry_wait') AND (next_attempt_at IS NULL OR next_attempt_at <= clock_timestamp()) AND enqueued_at < clock_timestamp() - :threshold`) | Conditional reclaim (generation + 1) / re-enqueue (updates `enqueued_at`) |
| R2 drift | `repositories` | `status = 'ready' AND deletion_pending = false` | Coalesced sync-job creation (periodic by design) |
| R3 embedding | `index_snapshots` | `status = 'published' AND embedding_status IN ('pending','partial')` (`failed` excluded; returns only via a new snapshot or manual retry) | Worker runs the content query for missing embeddings and creates `embed` jobs |
| R4 sync request | `repositories` | `sync_request_generation > sync_handled_generation` | D39 materialization |
| **R8 unverified hold (v1.0, A6)** | `repositories` | `hold_generation > hold_resolved_generation` (query adds `hold_last_placed_at < clock_timestamp() − :verify_grace`) | Re-check the hold under organization RLS, then request discovery for each affected installation through the shared D35-A1 statement (idempotency key `r8:<installation_id>:<cycle_id>`); the discover job verifies every held repository (§2.8.2, §2.8.6) |

**Maintenance read access** (column-limited grants + predicate-bounded **permissive** `FOR SELECT` policies `TO eeip_maintenance`, combined by OR with `org_isolation`; restrictive policies of other roles do not apply). Only identifier and predicate columns are readable; no content columns and no content tables:

| Source | Columns granted to `eeip_maintenance` |
|---|---|
| `ingestion_jobs` | `id, organization_id, job_type, status, lease_expires_at, enqueued_at, next_attempt_at` |
| `repositories` | `id, organization_id, status, deletion_pending, sync_request_generation, sync_handled_generation, sync_requested_at`; **v1.0:** `installation_id, hold_generation, hold_resolved_generation, hold_last_placed_at` (R8, ledger retention) |
| `index_snapshots` | `id, organization_id, repository_id, status, embedding_status` |
| `repository_installations` (v1.0) | `id, organization_id, external_installation_id, status, removed_at` (installation-cleanup discovery) |
| `repository_access_holds` (v1.0) | `organization_id, repository_id, source_key, hold_generation, placed_at` (ledger retention; plus DELETE) |
| `webhook_deliveries` (global, v1.0) | `delivery_id, installation_external_id, status, compensation_state, received_at, processed_at, failed_at, replay_count` (retention and cleanup predicates; plus DELETE of terminal rows) |

Each policy's `USING` equals that reconciler's predicate (for `repositories`, the OR of R2's, R4's and R8's). The existing approved maintenance tasks (GC, retention, organization purge, usage reconciliation) get command-specific permissive policies `TO eeip_maintenance` whose `USING` equals their task predicate (G2); this documents existing approved behaviour and does not extend it.

**Connection model:** discovery runs in the beat scheduler and `maintenance`-queue processes using a **dedicated pool** that logs in as **`eeip_scheduler`** (`LOGIN`, no direct grants, not superuser, no `BYPASSRLS`), whose only membership is `GRANT eeip_maintenance TO eeip_scheduler WITH INHERIT FALSE, SET TRUE` (ADMIN false). `eeip_maintenance` is `NOLOGIN`. Every maintenance transaction starts with `SET LOCAL ROLE eeip_maintenance` and asserts `current_user = 'eeip_maintenance'`; without it a scheduler connection has no privileges (fail closed). No savepoints inside the block; session-level `SET ROLE` is forbidden; no role default via `ALTER ROLE/DATABASE … SET role`; connections returned to the pool are reset (`RESET ROLE` / `DISCARD ALL` where supported). Tenant work is dispatched to the normal `eeip_worker` pool; `eeip_scheduler` never acts as `eeip_worker`.

**Advisory-lock allocation:** only the two-key form `pg_try_advisory_xact_lock(int4 namespace, int4 lock_id)` through one registry helper. A fixed 32-bit namespace is reserved for EEIP scheduler serialization; each reconciler and maintenance task has its own registered `lock_id` (R1 = 1, R2 = 2, R3 = 3, R4 = 4, **R8 = 8**; GC, retention, purge, usage, **installation-cleanup discovery, hold-ledger retention** = 10+). Different reconcilers never block one another. **Second namespace `ns_route` (v1.0, W-13c):** per-installation shared/exclusive locks for webhook receipt, operator replay and installation cleanup, taken only through the registry helper `eeip_route_lock(mode, provider, external_installation_id)` (§3.3.4). A lint rule forbids direct `pg_advisory*` calls and the single-`bigint` key form; the two key spaces are documented as non-overlapping [Verify]; third-party libraries are inventoried for advisory-lock use (§9). These locks are not the per-repository lock replaced by D14.

**Lock scope — batch-level serialization (v0.9 clarification).** The locks are **transaction-level**: each cycle-initialization or batch transaction takes the lock and releases it at its own commit or rollback, which keeps them pooler-safe (no lock outlives a transaction or is tied to a pooled session). The guarantee is therefore that **at most one initialization-or-batch transaction per reconciler runs at a time** — not that one scheduler invocation owns a whole run. Separate invocations of the same reconciler may interleave between batch transactions. An invocation whose try-lock fails ends its run (another invocation is processing that reconciler); it does not wait.

**Why interleaving is safe (no whole-run ownership needed):**

- Every initialization and batch transaction locks the reconciler's `reconciler_cursors` row `FOR UPDATE` after the try-lock and reads the **current persisted** `cycle_id`, `cycle_state` and cursor. No invocation keeps cursor state in memory between transactions.
- A batch reads only items strictly after the persisted cursor and advances the cursor before commit, so two batches — from the same or different invocations — never read the same items, and no item between them is skipped.
- Initialization runs only when the persisted state is `complete`; a batch runs only when it is `active` and only for the persisted `cycle_id`. An invocation can therefore never re-initialize a cycle that another invocation is still processing, nor process a stale cycle.
- Dispatch happens after each batch commit and is independent of which invocation ran the batch; worker execution re-validates eligibility, so ordering between invocations does not matter.
- The completion bound is a property of the cycle, not of an invocation: the cycle completes within `ceil(item_count/batch)+1` batch transactions in total, however they are distributed across invocations.

Even without the advisory lock (for example in a test hook), the `FOR UPDATE` on the cursor row alone serializes these transactions and preserves the same properties; the try-lock exists so that a contending invocation ends immediately instead of blocking a pooled connection.

**Isolation level — `READ COMMITTED` (v0.9 precision).** Every D40 initialization and batch transaction is started explicitly with `BEGIN ISOLATION LEVEL READ COMMITTED` (never relying on a database or session default). The interleaving argument above depends on each transaction reading the **latest committed** cursor row and cycle state after it has acquired the try-lock: under `READ COMMITTED` each statement takes a fresh snapshot, and `SELECT … FOR UPDATE` locks and returns the newest committed version of the row. Under `REPEATABLE READ` or `SERIALIZABLE` the transaction snapshot is fixed at its first statement, so a cursor row committed by another invocation between that snapshot and the lock would be read stale or raise a serialization failure; the design does **not** assume the same behaviour at those levels and they are not used for D40 transactions. The frozen-list population boundary is unaffected: it is defined by the single `INSERT … SELECT` statement's snapshot, which `READ COMMITTED` provides per statement.

**Try-lock contention (v0.9 precision).** When invocation A holds the reconciler's transaction-level advisory lock, invocation B's `pg_try_advisory_xact_lock` returns `false`; B rolls back and **ends that run** — it does not wait, read the cursor, or process a batch in that attempt. Work continues through later transactions: either A's own subsequent batch transactions, or a **later** scheduler invocation (or a later transaction of a still-running invocation) that acquires the lock, reads the persisted state, and processes a batch of the persisted active cycle. An invocation that acquires the lock **after** an initialization has committed reads `active` and processes a batch instead of initializing again.

**Frozen candidate-list cycles.** Bookkeeping lives in two global, maintenance-only tables (§3.1): `reconciler_cursors` (one row per reconciler: `cycle_id`, `cycle_state`, `cycle_started_at`, `item_count`, cursor, `last_run_at`) and `reconciler_cycle_items` (`reconciler`, `cycle_id`, `organization_id`, `candidate_id`).

*Cycle initialization* (one transaction):

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;            -- explicit; never REPEATABLE READ / SERIALIZABLE
SET LOCAL ROLE eeip_maintenance;                 -- assert current_user = 'eeip_maintenance'
SELECT pg_try_advisory_xact_lock(:eeip_sched_ns, :lock_id);
-- false → ROLLBACK; this invocation ends its run (another invocation holds the reconciler);
--         no cursor read, no initialization, no batch in this attempt
SELECT cycle_id, cycle_state FROM reconciler_cursors WHERE reconciler = :r FOR UPDATE;
-- cycle_state = 'active' → ROLLBACK and run batch transactions instead (never re-initialize an active cycle)
-- cycle_state = 'complete' → :next_cycle := cycle_id + 1
DELETE FROM reconciler_cycle_items WHERE reconciler = :r;            -- discard the finished cycle

WITH inserted AS (
  INSERT INTO reconciler_cycle_items (reconciler, cycle_id, organization_id, candidate_id)
  SELECT :r, :next_cycle, organization_id, id
  FROM   <source> WHERE <predicate>              -- ONE statement → ONE MVCC snapshot = the population boundary
  RETURNING 1
), n AS (
  SELECT count(*)::int AS item_count FROM inserted                   -- exact number of rows inserted
)
UPDATE reconciler_cursors c
SET    cycle_id               = :next_cycle,
       cycle_state            = CASE WHEN n.item_count = 0 THEN 'complete' ELSE 'active' END,
       cycle_started_at       = clock_timestamp(),
       item_count             = n.item_count,
       cursor_organization_id = NULL,
       cursor_id              = NULL,
       last_run_at            = clock_timestamp()
FROM   n
WHERE  c.reconciler = :r
RETURNING c.cycle_id, c.cycle_state, c.item_count;                   -- for logging and metrics only
COMMIT;
```

**Exact `item_count` (v0.9 clarification).** The candidate-list insertion and the cursor update are **one statement**: a data-modifying `WITH` whose `RETURNING 1` rows are counted and used in the same statement's `UPDATE`. The count is therefore exactly the number of rows inserted, derived from the same snapshot that defines the population, with no driver-reported row count and no separate PL/pgSQL `GET DIAGNOSTICS` step. (PostgreSQL documents that `RETURNING` output is the way a data-modifying `WITH` sub-statement communicates its changes to the main query; the main query cannot see the inserted rows by scanning the table [Verify on the selected version, §9].) Statement and transaction are atomic: the `DELETE` of the previous cycle's items, the candidate-list insertion, the count and the cursor update commit or roll back together. An empty population (`item_count = 0`) records the new cycle as `complete`, so the next invocation simply initializes again.

The population is exactly the rows visible to that single statement's snapshot: a row inserted by a transaction that commits later (even with an earlier `created_at`) is not in the list and is captured by the next cycle's initialization. No clock, `created_at`, transaction-duration or ID-ordering assumption is involved.

*Batch* (one transaction per batch; an invocation may execute up to *K* batch transactions within a time budget, each re-taking the lock and re-reading the persisted cursor; other invocations may interleave between them):

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;            -- explicit; never REPEATABLE READ / SERIALIZABLE
SET LOCAL ROLE eeip_maintenance;                 -- assert current_user = 'eeip_maintenance'
SELECT pg_try_advisory_xact_lock(:eeip_sched_ns, :lock_id);
-- false → ROLLBACK; this invocation ends its run (no batch in this attempt)
SELECT cycle_id, cycle_state, cursor_organization_id, cursor_id
FROM   reconciler_cursors WHERE reconciler = :r FOR UPDATE;
-- cycle_state = 'complete' → ROLLBACK and initialize instead; otherwise use the PERSISTED :cycle and cursor
SELECT i.organization_id, i.candidate_id
FROM   reconciler_cycle_items i
JOIN   <source> s ON s.organization_id = i.organization_id AND s.id = i.candidate_id
WHERE  i.reconciler = :r AND i.cycle_id = :cycle
  AND  (:cursor_org IS NULL OR (i.organization_id, i.candidate_id) > (:cursor_org, :cursor_id))
  AND  <predicate on s>                          -- skips items that became ineligible
ORDER  BY i.organization_id, i.candidate_id
LIMIT  :batch;
-- cursor := last row returned (unchanged if no row returned)
-- fewer than :batch rows → no eligible item remains after the cursor → cycle_state := 'complete'
UPDATE reconciler_cursors
SET    cursor_organization_id = :new_cursor_org, cursor_id = :new_cursor_id,
       cycle_state = :new_state, last_run_at = clock_timestamp()
WHERE  reconciler = :r AND cycle_id = :cycle;    -- same row still locked by this transaction
COMMIT;
-- after commit: dispatch one eeip_worker task per organization carrying (organization_id, [candidate_ids])
```

**Cursor advancement and completion (requirement):** ineligible items are skipped *inside* the scan, so the query returns fewer than `:batch` rows only when no eligible item remains after the cursor; the cursor always moves to the last returned key, which is strictly greater than the previous cursor. Because the item list is immutable for the cycle, every batch transaction either advances the cursor or completes the cycle, and a cycle completes within at most `ceil(item_count / batch) + 1` batch transactions. A cycle can never remain active indefinitely. Metrics: cycle duration, items per cycle, batches per cycle, outstanding candidates; alert thresholds on each.

**Worker execution:** each dispatched task sets `app.org_id` from the message and processes each ID with a **conditional statement that re-evaluates current eligibility** under organization RLS (e.g. R1 reclaim `WHERE id = :id AND status = 'running' AND lease_expires_at <= clock_timestamp()`; R4 = D39 materialization; R2 coalesced creation; R3 content query). A wrong organization/ID pair matches zero rows. Duplicate or late dispatches therefore have no extra effect.

**Recovery and starvation:**

| Situation | Behaviour |
|---|---|
| Candidate becomes ineligible before the cursor reaches it | Skipped by the batch predicate; not dispatched; cursor advances |
| Existing candidate becomes eligible (behind or ahead of the cursor) during a cycle | Not in the frozen list; captured at the next initialization |
| Row inserted by a transaction that commits after initialization | Not in the frozen list; next cycle |
| Batch committed, dispatch message lost, task failed or worker crashed | Candidate still eligible → included in the next cycle; worker re-validates |
| Scheduler crash during initialization | Whole initialization rolls back; repeated on the next run |
| Scheduler crash during a batch (before commit) | Cursor unchanged; same batch re-read; idempotent outcome |
| Scheduler crash after cycle completion, before the next cycle | `complete` is persisted; the next run initializes the next cycle |
| Two overlapping invocations of the same reconciler | Batch-level serialization: at most one initialization-or-batch transaction runs at a time; the contending invocation's try-lock fails and it ends its run. Invocations may interleave between batches; each transaction re-reads the persisted cycle and cursor under `FOR UPDATE`, so no batch is processed twice, none is skipped, and an active cycle is never re-initialized |
| Two invocations attempt to initialize at the same time | Invocation A acquires the try-lock and initializes. Invocation B's try-lock returns `false` while A holds it, so B rolls back and **ends that run** without reading the cursor or processing a batch. A later invocation (or a later transaction) that acquires the lock after A's initialization has committed reads the persisted `active` state and processes a batch — it never initializes again |
| R1 candidate remains unresolved (worker task keeps failing) | Re-dispatched every cycle; the cursor moves on, so others are not blocked; alert on candidate age |
| R1 queued job blocked by a running sync | Each dispatch re-enqueues it and updates `enqueued_at`, removing it from the predicate until the threshold passes again; runs after the running sync ends |
| R3 embeddings keep failing | Embed jobs retry; at max attempts `embedding_status = 'failed'`, which leaves the predicate, so the candidate is not re-dispatched indefinitely; health shows the failure |

No candidate eligible at an initialization is skipped in that cycle, and every candidate that becomes eligible later is captured by the next initialization, which starts as soon as the current cycle completes.

**`reconciler_cycle_items` indexes, cleanup and retention:**

- Primary key `(reconciler, cycle_id, organization_id, candidate_id)` serves the batch scan (key-ordered range per reconciler and cycle). No other index.
- Each candidate source has a partial index on `(organization_id, id)` matching its predicate (R1: active and stale job states; R2: ready repositories; R3: published snapshots with incomplete embeddings; R4: `WHERE sync_request_generation > sync_handled_generation`), so initialization and the batch join stay index-driven.
- **Cleanup:** the next initialization of the same reconciler deletes the previous cycle's items in the same transaction, so at most one cycle's items exist per reconciler.
- **Retention:** items exist only for the lifetime of one cycle. They contain only organization and candidate identifiers (no content). A maintenance check alerts if a reconciler's `cycle_started_at` exceeds its maximum expected cycle duration.

**Tests (D40):**

| Test | Expected |
|---|---|
| Late-committing insert: transaction A inserts before initialization and commits after | Not processed in cycle *c*; processed in cycle *c+1* |
| Continuous candidate arrivals during a cycle, faster than the batch rate | Cycle *c* completes within `ceil(item_count/batch)+1` batches; arrivals processed in cycle *c+1* |
| Candidate becomes ineligible before the cursor reaches it | Skipped; not dispatched; cursor advances; cycle completes |
| Existing candidate becomes eligible behind the cursor | Not processed in cycle *c*; processed in cycle *c+1* |
| Batch committed, dispatch message lost | Processed in cycle *c+1*; worker re-validates; no duplicate effect |
| Scheduler crash during initialization / during a batch / after completion | Rolled back and repeated / same batch re-read / next cycle starts normally |
| Two overlapping scheduler invocations of the same reconciler | At most one initialization-or-batch transaction at a time; the contending invocation's try-lock fails and it ends its run |
| Two invocations interleaving batches (A: batch 1, B: batch 2, A: batch 3) | Each batch starts from the cursor persisted by the previous one; union of processed items = the frozen list minus ineligible items; no item processed twice; cycle completes within `ceil(item_count/batch)+1` batch transactions in total |
| Same with the advisory lock disabled (test hook) | `FOR UPDATE` on the cursor row alone serializes the transactions (the second blocks instead of exiting, then reads the committed state); same result |
| Two invocations race to initialize a `complete` cycle (lock enabled) | Exactly one initialization (`cycle_id` increments once). The losing invocation's try-lock returns `false`; it rolls back and ends its run with **no** cursor read, initialization or batch in that attempt |
| Later invocation after a committed initialization | Acquires the lock, reads the persisted `active` state and current cursor, processes a batch of that cycle; does not re-initialize |
| Interleaved invocations at `READ COMMITTED` (A commits a batch while B is waiting to start; B then acquires the lock) | B's `SELECT … FOR UPDATE` returns A's committed cursor; B continues from it; no duplicate or skipped items |
| Isolation level enforcement | Every D40 initialization and batch transaction runs at `READ COMMITTED` regardless of the database or session default (verified by an assertion on `current_setting('transaction_isolation')` in the helper); behaviour under `REPEATABLE READ` / `SERIALIZABLE` is not assumed and those levels are not used |
| Invocation holding a stale view (read `active` for cycle *c*, cycle *c* completed and *c+1* initialized before its next transaction) | Its next transaction re-reads the persisted state and works on *c+1*; nothing is written for *c* |
| Initialization `item_count` exactness | `item_count` equals the number of rows in `reconciler_cycle_items` for the new cycle, including under concurrent candidate inserts and deletes |
| Initialization with an empty population | `item_count = 0`, `cycle_state = 'complete'`, `cycle_id` incremented; no items; no dispatch |
| Failure inside initialization (e.g. error after the `DELETE`, or during the `WITH` statement) | Whole transaction rolls back: previous cycle's items, count and cursor unchanged |
| R1 unresolved expired lease; R1 queued job blocked by a running sync | Re-dispatched per cycle without blocking others, age alert / re-enqueued at most once per threshold window |
| R3 embeddings failing until max attempts | Candidate leaves the predicate at `failed` |
| Property test: random arrivals, removals and eligibility changes | Every cycle completes within its item-count bound; no eligible candidate is skipped across two consecutive cycles |
| Empty candidate set | Initialization records `complete`; no dispatch |
| Maintenance reads non-granted columns or content tables; writes `ingestion_jobs`/`repositories` | Permission denied |
| Maintenance reads rows outside its policy predicate | Zero rows |
| Worker task with a wrong or forged `organization_id` | Zero rows matched; no change |
| `reconciler_cursors` / `reconciler_cycle_items` accessed by `eeip_api`, `eeip_worker`, `eeip_lifecycle` | Permission denied |
| Membership of `eeip_maintenance` other than `eeip_scheduler`, or inheriting membership (schema guard) | Fails |
| **R8 (v1.0):** hold committed, delivery row later purged (source lost) | R8 discovers the repository after `:verify_grace`; discover job verifies; hold resolved |
| **R8:** discover job reclaimed between capture and decision; old worker resumes | Old worker's fenced check fails; no writes; the new run decides once |
| **R8:** three held repositories — `PRESENT`, `NOT_ACCESSIBLE`, `UNKNOWN` | First released and second revoked in one fenced transaction; job `retry_wait`; rerun verifies only the third |
| **R8:** request while a discovery is already running | Pending discover job created (D35-A1); it captures newer holds when it runs |
| **R8:** completion after lease expiry (test clock hook) | Completion assertion fails; whole transaction rolls back; reclaimed run decides |

#### 2.8.5 Celery trust boundary (G1 — Approved amendment to D14, v0.9)

- **Assumptions:** the broker (Redis) and task producers (API, workers, beat/scheduler) are platform-internal. Redis is network-isolated, requires authentication, is not exposed outside the platform network, and uses TLS where the deployment supports it [Verify]. Only EEIP services hold broker credentials.
- **Messages are routing hints, never authorization.** Job tasks carry `(organization_id, job_id)`; other tasks carry only identifiers (`process_webhook(delivery_id)`, `materialize_sync_request(organization_id, repository_id)`, reconciler dispatches `(organization_id, [candidate_ids])`). No tokens, payloads, SQL or content.
- **Re-validation:** the worker sets `app.org_id` from the message and acts only through conditional statements under organization RLS (D14 claim, fenced writes, D39 generation predicates, reconciler predicates). A mismatched or forged pair matches zero rows; the message is dropped and logged as a security event.
- **What a message cannot do:** grant access to another organization, widen repository scope (`app.repo_ids` is not used by workers), bypass fencing, or produce content for any user — content reaches users only through the API's authorization path.
- **Residual risk (accepted for MVP):** an attacker with broker write access could cause denial of service or redundant idempotent work, but cannot read or move data across tenants. Celery message signing is a [Future] option.

#### 2.8.6 Access holds and GitHub verification (A4 — Approved, v1.0: W-9r2, W-11r, W-14r2, W-15r, S-1)

**Principle.** No webhook payload and no listing absence is applied as authoritative access state. A revocation-type signal (a **hint**) does two things: it immediately places a **non-destructive access hold** that makes the repository unreadable (reads fail closed; T2 does not depend on the GitHub API), and it triggers **verification** of the current state with GitHub. Only a **pull observation** — a verification read or a listing — can revoke or release, and observations are ordered by the database time at which they started and by the hold generation they captured. A hold never deletes data and never changes project assignments.

**Hint sources (`effect_class = 'revocation'`):** `installation.deleted`; `installation_repositories.removed`; `repository` deleted or transferred; absence from a complete discovery listing. Installation **suspension is not** a revocation hint (approved D37: suspension pauses new jobs and does not revoke reads), but **holds already placed persist while an installation is suspended**, because a repository cannot be verified without a token (S-1 — fail closed for reads, non-destructive).

**Schema** (§3.3.2, §3.3.4): `repositories.hold_generation` and `hold_resolved_generation` (bigint, default 0, CHECK `hold_resolved_generation <= hold_generation`), `hold_last_placed_at`; the insert-only ledger `repository_access_holds` with PK `(organization_id, repository_id, source_key)` and UNIQUE `(organization_id, repository_id, hold_generation)`. A repository is **held** iff `hold_generation > hold_resolved_generation`; the readable predicate requires equality (§5.3.1).

**Placement** (TX-C1, TX-H, discovery absence; lock order: source row → job rows if any → repositories in `id` order → ledger → audit):

```sql
-- source already locked (delivery row FOR UPDATE, or discover job fenced per D14)
SELECT id FROM repositories
WHERE  organization_id = :org AND id = ANY(:affected) AND installation_id = :inst
ORDER  BY id FOR UPDATE;
WITH todo AS (
  SELECT r.id FROM repositories r
  WHERE  r.organization_id = :org AND r.id = ANY(:locked_ids)
    AND  NOT EXISTS (SELECT 1 FROM repository_access_holds h
                     WHERE h.organization_id = :org AND h.repository_id = r.id
                       AND h.source_key = :source_key)          -- 'delivery:<id>' or 'discover:<job_id>'
), bumped AS (
  UPDATE repositories r
  SET    hold_generation = r.hold_generation + 1, hold_last_placed_at = clock_timestamp()
  FROM   todo WHERE r.organization_id = :org AND r.id = todo.id
  RETURNING r.id, r.hold_generation, r.hold_resolved_generation
), ins AS (
  INSERT INTO repository_access_holds (organization_id, repository_id, source_key, hold_generation, placed_at)
  SELECT :org, b.id, :source_key, b.hold_generation, clock_timestamp() FROM bumped b
  RETURNING repository_id, hold_generation
)
SELECT i.repository_id, i.hold_generation,
       (b.hold_generation - 1 = b.hold_resolved_generation) AS became_held
FROM   ins i JOIN bumped b ON b.id = i.repository_id;
-- audit 'access_hold_placed' only for rows with became_held = true (D31, same transaction)
```

- **Duplicate sources never increment twice:** the `NOT EXISTS` check runs under the source lock; as a backstop the ledger PK is enforced **without** `ON CONFLICT`, so a duplicate aborts the whole statement including the increment.
- **Exact generation per source:** the ledger row is inserted in the same statement from the increment's `RETURNING` and never updated.
- **Distinct concurrent hints get distinct generations:** the repository row lock serializes them; the ledger's UNIQUE generation key proves it.
- **Affected set:** computed from **current database state**, scoped to the event's installation — `installation.deleted` → all repositories with `installation_id = :inst` and `status <> 'deleted'`; repository-level events → rows matching the external IDs in `event_data` **and** `installation_id = :inst`. A repository that has moved to another installation is never held by an old installation's event.

**Capture (V0)** — one statement, no transaction held during GitHub calls:

```sql
SELECT hold_generation AS vg, installation_id AS vinst, clock_timestamp() AS vs
FROM   repositories WHERE organization_id = :org AND id = :r;
```

Any hint committed after this read has a generation greater than `vg`.

**Decision transaction.** Fenced by its source: the delivery claim (`webhook_deliveries` row `FOR UPDATE` with `claim_generation`, `status = 'processing'` and unexpired lease — §4.1.1) or the D14 job (discover job row `FOR UPDATE` with generation, `running` and unexpired lease). Lock order: source → active `sync`/`embed` job rows of repositories to revoke (`id` order) → repositories (`id` order, `FOR UPDATE`) → writes → audit.

```sql
-- PRESENT → guarded release (resolves ONLY generations captured by this verification)
UPDATE repositories
SET    hold_resolved_generation = :vg, metadata_observed_at = :vs
WHERE  organization_id = :org AND id = :r
  AND  :vg <= hold_generation                                   -- never beyond what exists
  AND  hold_resolved_generation < :vg                           -- something captured is unresolved
  AND  installation_id = :vinst                                 -- not reassigned meanwhile
  AND  status NOT IN ('revoked','deleted')                      -- lifecycle permits release
  AND  (metadata_observed_at IS NULL OR metadata_observed_at < :vs)  -- no newer pull observation
RETURNING hold_generation, hold_resolved_generation;
-- row returned AND hold_resolved_generation = hold_generation → audit 'access_hold_released' (exactly once)
-- row returned AND still held (newer hint) → no tenant audit; outcome 'partially_resolved'
-- no row → no tenant write; outcome 'superseded'

-- NOT_ACCESSIBLE / INSTALLATION_GONE → approved revocation transaction (§2.8.2) ONLY IF, on the locked row:
--   hold_generation = :vg AND installation_id = :vinst AND status NOT IN ('revoked','deleted')
--   AND (metadata_observed_at IS NULL OR metadata_observed_at < :vs);
--   it also sets hold_resolved_generation = :vg and metadata_observed_at = :vs.
--   Otherwise no tenant write; outcome 'superseded'.
-- UNKNOWN → no state change; the hold stays; the source retries (TX-D or D14 retry_wait).
```

**Ordering rules (installation-scoped; last observation wins):**

1. **Holding is always safe**: any hint may place a hold; a hold never deletes data or changes assignments.
2. **Revoke only on authoritative absence**, observed by a verification that captured the **current** generation (`hold_generation = :vg`), and only if no pull observation that started later has been applied.
3. **Release only on observed presence**, and only for generations captured before that observation started (`hold_resolved_generation` moves to `:vg`, never beyond).
4. **Scope by installation**: holds, releases and revocations apply only while `installation_id` equals the captured value.
5. **Time source**: `:vs`, `:listing_started_at` and hold timestamps are database `clock_timestamp()` values (D14 clock rule).

**Liveness when a guard blocks a decision:** a newer hint has its own verification (its generation is newer); a newer pull observation captured a generation ≥ `vg` and decides itself; a reassigned repository is decided by its new installation's discovery; a `revoked`/`deleted` repository can become readable again only through a later discovery presence observation, which releases the generations it captured. R8 (§2.8.4) re-verifies any hold that stays unresolved past `:verify_grace`, independently of the source record. A hold can therefore never be orphaned silently; a hold-age alert fires in addition.

**Audit rule — only real readability changes:**

| Event | Tenant audit event |
|---|---|
| Repeated placement for the same source (reclaim, repeated or concurrent TX-H) | None (ledger conflict; no increment) |
| New hint on a repository already held | None (ledger row records it) |
| Unheld → held | `access_hold_placed`, exactly once |
| Held → unheld through a guarded release | `access_hold_released`, exactly once |
| Confirmed revocation | The approved revocation audit event (no `access_hold_released`) |
| Superseded or partially resolved verification | None (outcome code on the source row, plus metrics) |

**Verification protocol (W-15r).** Runs in workers only (the API never mints tokens, D25), outside any database transaction, with the HTTP client configured **not to follow redirects**. Only documented REST routes are used:

| Step | Call | Credential |
|---|---|---|
| A | `GET /app` (control: proves the App JWT is valid) | App JWT |
| B | `GET /app/installations/{installation_id}` | App JWT |
| C | `POST /app/installations/{installation_id}/access_tokens` with `repository_ids: [<numeric id>]`, `permissions: {metadata: "read"}` | App JWT → **verification token** (§5.4.0) |
| D | `GET /repos/{owner}/{repo}` using the `full_name` returned for that ID in C's `repositories` field — never the stored name | Verification token |

| Classification | Evidence required |
|---|---|
| **PRESENT** | A 200; B 200 with `suspended_at` null; C 201 and its `repositories` include the numeric ID; D 200 and `response.id` equals the stored numeric ID |
| **NOT_ACCESSIBLE** | A 200; B 200 and active **before and after**; C → **422** twice, at least `Δ_confirm` apart. A 404 from D is **never** used. Optional label "exists, not in installation" only for public repositories via an unauthenticated D (label only; same outcome) |
| **INSTALLATION_GONE** | A 200; B → **404** twice, at least `Δ_confirm` apart; C → 404 |
| **SUSPENDED** | B 200 with `suspended_at` set (C → 403 corroborates); handled per S-1 |
| **UNKNOWN** | Anything else: A not 200; 5xx, timeouts, network errors; 401; 403/429 with rate-limit headers; a 422 without an active installation confirmed by B before and after; C 201 without the ID; D 404 after a successful C; D returning another `id`; D returning 301 (rename race — never followed, retried) |

The 422, 403 and 404 semantics of token minting, the `repositories` field of the token response and the 301 behaviour are **not yet validated** and require live API validation before M3 (§9). `Δ_confirm` is set with OD-7.

**Recovery after a crash.** A hold and its source record commit together (TX-C1 sets `processing_stage = 'verifying'`; discovery holds commit with the job). Crash before verification → lease expiry → reclaim → placement is a no-op (ledger) → V0 and verification run. Delivery attempts exhausted → `failed` + compensation (§4.1.1) → discover job verifies. Source record lost or purged → R8. Verification `UNKNOWN` indefinitely → hold persists (reads blocked, nothing deleted) and the hold-age alert fires.

**Tests (A4):**

| # | Test | Expected (counters written as `(gen, resolved)`) |
|---|---|---|
| H-1 | Duplicate source: place `delivery:A`; repeat after reclaim; concurrent TX-H with the same key | (1,0) after the first, unchanged afterwards; one ledger row (generation 1); one `access_hold_placed` |
| H-2 | Forced duplicate (test hook bypasses `NOT EXISTS`) | PK violation aborts the statement; counters unchanged; no audit |
| H-3 | 10 concurrent distinct sources from (0,0) | (10,0); ledger generations exactly {1..10}; exactly one `access_hold_placed` |
| H-4 | Partial resolution: PRESENT with `vg = 4` at (10,0) | (10,4); still held; no release audit; outcome `partially_resolved` |
| H-5 | Release with `vg = 11` at (10,4) (test hook) | 0 rows (`:vg <= hold_generation`) |
| H-6 | Release with an older capture `vg = 3` at (10,4) | 0 rows; `superseded` |
| H-7 | Two concurrent PRESENT with `vg = 10` at (10,4) | One → (10,10) with one `access_hold_released`; the other re-evaluates after the row lock, 0 rows, `superseded` |
| H-8 | New hold after release, from (10,10) | (11,10), `became_held`, a new `access_hold_placed`; later PRESENT `vg = 11` → (11,11) and one new release |
| H-9 | Release races a newer hint: capture `vg = 10` at (10,9); hint commits (11,9); PRESENT | (11,10); still held; no release audit |
| H-10 | Release races a newer pull observation (stamp > `vs`) | 0 rows; `superseded` |
| H-11 | Installation reassigned during verification (PRESENT and NOT_ACCESSIBLE variants) | 0 rows; no change |
| H-12 | Placement with `app.org_id` unset or another organization | 0 rows locked; row-count assertion fails; ledger insert with a wrong organization rejected by `WITH CHECK` |
| H-13 | Privileges: `eeip_worker` UPDATE/DELETE on the ledger; `eeip_api` SELECT on the ledger | Denied |
| H-14 | **Stale removal hint** (repository re-added on GitHub, rediscovered and reselected before the old removal is processed for the first time) | Hold then release; no revocation; no deletion job; project assignments still effective |
| H-15 | Genuine removal; EEIP deselects and reselects meanwhile | Verification `NOT_ACCESSIBLE` → revoked |
| H-16 | GitHub order remove → add, delivered in both orders; remove → add → remove in all six delivery orders | Final state present / absent respectively |
| H-17 | Verification V (start *s1*) absent; discovery (start *s2 > s1*) present commits first, and the reverse commit order | The newest start wins; no wrong revocation |
| H-18 | GitHub 5xx or rate limit during verification | Hold persists; retries; exhaustion → compensation; reads blocked throughout; nothing deleted |
| H-19 | Stale `installation.deleted` for an old installation after reinstallation | Repositories now on the new installation unaffected |
| H-20 | Crash between TX-C1 and the decision | Reclaim; placement no-op; verification repeated; one outcome |
| H-21 | Webhook verification vs R8/discover verification on the same repository, all PRESENT/NOT_ACCESSIBLE combinations, capture and commit orders varied | Exactly one transition per generation; at most one release, one revocation, one deletion job |
| H-22 | Multi-repository placements and decisions with permuted input orders, concurrent with webhook TX-C2 and installation-level TX-C1 | No deadlock-detector aborts across randomized runs (`id`-ordered locking) |
| V-1 | Mocked GitHub responses for every classification row; single 422; 422 confirmed; installation 404 with valid JWT control; JWT control 401; contradictory before/after installation checks; D 301; D with another `id`; C 201 without the ID | Matches the classification table; never revokes on a D 404 |

### 2.9 Repository status lifecycle

```mermaid
stateDiagram-v2
  [*] --> discovered
  discovered --> selected: admin selects
  selected --> indexing
  indexing --> ready: first snapshot published
  indexing --> error
  error --> indexing: retry / manual reindex
  ready --> ready: later snapshots published (old snapshot stays active until then)
  ready --> discovered: admin deselects (content deleted)
  discovered --> revoked
  selected --> revoked
  indexing --> revoked
  ready --> revoked: installation removed / disconnect
  error --> revoked
  revoked --> deleted: deletion job completes
  deleted --> [*]
```

Repository status describes the repository; snapshot status (§3.2) describes each build. A `ready` repository can have a `building` snapshot in progress while its active snapshot keeps serving queries.

**Deletion in progress (v0.7):** the transitions `ready --> discovered` (deselect) and `* --> revoked` set `repositories.deletion_pending = true` in the revocation/deselection transaction (§2.8.2). While it is true, the repository cannot be re-selected, discovery does not modify it, and no sync or embed work can commit. The `delete_repository` job's fenced completion clears the flag (and moves `revoked` to `deleted`).

**Access holds (v1.0) are not a status.** A hold (`hold_generation > hold_resolved_generation`, §2.8.6) is orthogonal to the lifecycle above: it makes a repository in any status unreadable until a guarded release or a confirmed revocation, and never changes `status`, `deletion_pending` or project assignments.

---

## 3. Database design

### 3.1 Conventions

- **Primary keys:** UUID, time-ordered, generated in the application.
- **Tenant ownership:** every tenant-owned table has `organization_id uuid NOT NULL`.
- **Composite tenant foreign keys — mandatory.** Every foreign key from a tenant-owned table to another tenant-owned table includes `organization_id`, and repository-scoped tables also include `repository_id` (full rules in §3.8). The only single-column foreign keys from tenant tables point to global tables (`users`, `embedding_models`).
- **Timestamps:** `created_at`, `updated_at` as `timestamptz NOT NULL DEFAULT now()`.
- **Deletion:** soft delete only for organizations and repositories; hard delete elsewhere.
- **Enumerations:** `text` + `CHECK` constraint.
- **Row-Level Security:** enabled and **forced** on every tenant table; every policy has both `USING` (reads) and `WITH CHECK` (writes); settings are read with `current_setting(name, true)` so an unset context yields `NULL` and **no rows** (fail closed). Full policies in §3.8.
- **Database roles:**

| Role | Used by | Privileges |
|---|---|---|
| `eeip_migrator` | Alembic | Owns tables; DDL |
| `eeip_api` | API process | DML subject to RLS with **organization and repository scope**; not owner; no `BYPASSRLS`; `INSERT, SELECT` only on `audit_events` |
| `eeip_worker` | Celery workers | DML subject to RLS with **organization scope** (indexing needs every repository in the job's organization); not owner; no `BYPASSRLS`. **v1.0 (PN-1):** this describes the intended capability; actual privileges are explicit, per-table and column-level wherever UPDATE is involved, as listed in §3.1.1 |
| `eeip_maintenance` | Named cross-tenant maintenance tasks (GC, retention, organization purge, usage reconciliation) and reconciler **discovery** (D40) | `NOLOGIN`. Narrow grants on specific tables; column-limited SELECT and predicate-bounded permissive policies for reconciler discovery (§2.8.4); full access to `reconciler_cursors` / `reconciler_cycle_items`; no tenant business writes for reconcilers (those run as `eeip_worker`); every run audited |
| `eeip_scheduler` (D40) | Login role of the beat scheduler and `maintenance`-queue discovery pool | `LOGIN`; no direct grants; not superuser; no `BYPASSRLS`; only membership `eeip_maintenance` **WITH INHERIT FALSE, SET TRUE** (ADMIN false); assumes the role per transaction with `SET LOCAL ROLE eeip_maintenance` |
| `eeip_lifecycle` (D38) | Assumed by the API with `SET LOCAL ROLE` **only** inside the admin revocation/deselection transaction | `NOLOGIN`, not owner, no `BYPASSRLS`; **no privilege on any content table**; column-limited `SELECT`/`UPDATE`/`INSERT` on `ingestion_jobs` and `SELECT`/`UPDATE` on `repositories` only; command-specific restrictive policies on `app.repo_management_ids` (§3.8.3.1). `eeip_api` is granted membership with `INHERIT FALSE, SET TRUE`, so it can switch to the role but does not inherit its privileges or policies |
| `eeip_operator` (v1.0, W-12r) | Assumed with `SET LOCAL ROLE` **only** inside the operator-replay transaction (§4.1.2) | `NOLOGIN`, not owner, no `BYPASSRLS`; no tenant-table privilege; privileges exactly as in §4.1.2. Each operator has a **per-person, short-lived login** (`op_<id>`, issued by a credential broker after SSO and MFA) granted `eeip_operator` **WITH INHERIT FALSE, SET TRUE** (ADMIN false) and nothing else, so a login has no privileges until it switches role |

**Staged role creation (X-9 / OD-12, v1.0):** roles are created in the milestone that first needs them — **M1:** `eeip_migrator`, `eeip_api`, `eeip_worker` (roles only; table privileges arrive with each table's migration from M2); **M3:** `eeip_lifecycle`, `eeip_operator`; **M4:** `eeip_scheduler`, `eeip_maintenance`.

`delete_repository` jobs are ingestion jobs: they run on the `maintenance` queue as `eeip_worker` within one organization's RLS scope (fenced as in §2.8.2), not as `eeip_maintenance`.

**Global tables** (no `organization_id`, no RLS, no tenant source content) and their access rules:

| Table | `eeip_api` | `eeip_worker` | `eeip_maintenance` | Writes otherwise |
|---|---|---|---|---|
| `users`, `user_sessions` | SELECT, INSERT, UPDATE (identity and session lifecycle) | — | DELETE (expired sessions) | — |
| `embedding_models` | SELECT | SELECT | — | Rows managed only by migrations/seed data (`eeip_migrator`) |
| `provider_price_tables` | SELECT | SELECT | — | Migrations/seed data (`eeip_migrator`) |
| `webhook_deliveries` | INSERT, SELECT (receipt and delivery-ID deduplication) | SELECT; **column-limited UPDATE (W-7, v1.0)** on `status, attempts, claim_generation, lease_expires_at, first_claimed_at, next_attempt_at, dispatched_at, processing_stage, last_error_code, failed_at, organization_id, processed_at, compensation_state, compensation_dispatched_at, compensated_at, alerted_at` — never `delivery_id, event, action, installation_external_id, event_data, received_at, effect_class, replay_count` | DELETE of **terminal rows only** (retention, W-6) with column-limited SELECT on the predicate columns | `eeip_operator`: replay transition only (§4.1.2) |
| `installation_routes` (D37) | **INSERT only** (install callback, same transaction as `repository_installations`) | **SELECT only** (routing) | **None (v1.0, W-13r):** routes are removed only by the `ON DELETE CASCADE` from `repository_installations` | — |
| `operator_audit_events` (v1.0, W-12r) | — | — | DELETE (retention, longer than delivery retention) | `eeip_operator`: INSERT `(delivery_id, reason, ticket_ref)`, SELECT `(xact_id, delivery_id)`; append-only otherwise |
| `reconciler_cursors` (D40) | — | — | SELECT, INSERT, UPDATE | — |
| `reconciler_cycle_items` (D40) | — | — | SELECT, INSERT, DELETE (identifiers only; one cycle per reconciler; deleted at the next initialization) | — |

**Connection and pool rules for roles assumed with `SET LOCAL ROLE`** (`eeip_lifecycle`, `eeip_maintenance`, and from v1.0 `eeip_operator`; D38 C8, D40, W-12r): the assuming login role must be the **session user** (`eeip_api` for `eeip_lifecycle`, `eeip_scheduler` for `eeip_maintenance`, the per-person `op_<id>` login for `eeip_operator`, which connects directly without a pooler) holding the SET option; roles are assumed only with `SET LOCAL ROLE` inside a transaction (session-level `SET ROLE` is forbidden by lint); no role default is configured via `ALTER ROLE … SET role` or `ALTER DATABASE … SET role` (which would change what `RESET ROLE` returns to); no savepoints inside the role-switched block; connections returned to a pool are reset (`RESET ROLE` / `DISCARD ALL` where the pooler supports it). PostgreSQL **≥ 16** is required for `WITH INHERIT … , SET …` membership options; the selected major version is **PostgreSQL 18** (P-4, 8 Dec 2026; §9).

Single-column foreign keys from tenant tables may point only to `users` and `embedding_models` (§3.1 conventions); `installation_routes` references tenant tables with composite foreign keys (§3.3.4). **Exception (v1.0, W-13r):** `repository_installations` has one organization-bound, deferrable composite FK to the global `installation_routes` table (§3.3.4).

#### 3.1.1 Privilege inventory (PN-1 — Approved, v1.0)

**Intent vs actual privileges.** The role table above states intended capability. **No PostgreSQL privileges exist yet**: there is no database, and v0.9 contained no `GRANT` statement for `eeip_worker` (the only literal grants were for `eeip_lifecycle`). M1 creates roles only; each table's privileges are created by the migration that creates the table (M2 onward), exactly as listed here.

**Rules:**

1. **Explicit grants only.** `ALTER DEFAULT PRIVILEGES` is forbidden for every application role (`eeip_api`, `eeip_worker`, `eeip_lifecycle`, `eeip_maintenance`, `eeip_scheduler`, `eeip_operator`). Table-level UPDATE is not granted to application roles; UPDATE is column-level, because a table-level UPDATE grant covers every column and column-level revokes do not narrow it.
2. **Allow-list test.** The schema guard (§3.8.7) compares `information_schema.role_table_grants` and `role_column_grants` with a checked-in allow-list and fails on any extra or missing grant.
3. SELECT includes every column a statement reads in `WHERE` or `RETURNING`; `INSERT … ON CONFLICT DO UPDATE` needs INSERT, UPDATE on the updated columns and SELECT on referenced columns; row locks (`FOR UPDATE`/`FOR SHARE`) need UPDATE on at least one column.

**`eeip_worker` inventory** (paths: **D** discover, **S** sync and publish, **E** embed incl. B4 usage, **X** `delete_repository`, **W** webhook processing and compensation, **M** D39 materialization, **R** D40 worker tasks incl. R8, **C** installation cleanup):

| Table | `eeip_worker` privileges | Paths |
|---|---|---|
| `organizations` | SELECT `(id, status)` | All |
| `org_ai_settings` | SELECT | E |
| `repository_installations` | SELECT; UPDATE `(status, suspended_at, removed_at, state_observed_at, updated_at)`; DELETE (policy: `status = 'removed'` only) | D, W, C |
| `repositories` | SELECT; INSERT; UPDATE `(status, deletion_pending, installation_id, full_name, default_branch, visibility, is_archived, metadata_observed_at, active_snapshot_id, indexed_commit_sha, last_synced_at, last_error_code, last_error_message, sync_handled_generation, hold_generation, hold_resolved_generation, hold_last_placed_at, deleted_at, updated_at)`; **no DELETE**. Not updatable: `id, organization_id, provider, external_repo_id, sync_request_generation` (API only, D39), `index_settings` (admin via API), `created_at` | D, S, X, W, M, R |
| `branches` | SELECT, INSERT, DELETE; UPDATE `(head_sha, is_default)` | S, X |
| `index_snapshots` | SELECT, INSERT, DELETE; UPDATE `(status, graph_status, embedding_status, stats, error_code, error_message, published_at)` | S, E, X |
| `commits`, `commit_files` | SELECT, INSERT, DELETE; no UPDATE | S, X |
| `file_versions` | SELECT, INSERT, DELETE; UPDATE `(is_active, last_touched_at)` | S, X |
| `symbols`, `code_chunks`, `file_imports` | SELECT, INSERT; no UPDATE; DELETE only where `delete_repository` deletes directly rather than by cascade | S, E, X |
| `chunk_embeddings` | SELECT, INSERT, DELETE; UPDATE `(embedding, updated_at)` for the upsert on `(chunk_id, embedding_model_id)` | E, X |
| `graph_nodes`, `graph_edges` | SELECT, INSERT; UPDATE on non-identity columns only (§3.8.7 immutability tests); DELETE of repository-scoped rows | S, X |
| `codeowners_rules`, `secret_findings` | SELECT, INSERT, DELETE | S, X |
| `services`, `service_mappings` | SELECT only | S |
| `repository_summaries` | SELECT, INSERT, DELETE (generation path confirmed in M11) | X, M11 |
| `connector_sync_runs` | SELECT, INSERT; UPDATE `(status, to_sha, stats, rate_limit_remaining, error_code, error_message, finished_at)` | D, S |
| `ingestion_jobs` | SELECT; INSERT `(id, organization_id, repository_id, installation_id, snapshot_id, embedding_model_id, sync_run_id, job_type, status, idempotency_key, target_commit_sha, max_attempts, next_attempt_at)`; UPDATE `(status, lease_generation, lease_owner, lease_expires_at, heartbeat_at, attempts, next_attempt_at, enqueued_at, error_code, error_detail, celery_task_id, started_at, finished_at, snapshot_id, target_commit_sha, sync_run_id)`; no DELETE | All |
| `model_usage_events` | SELECT, INSERT; UPDATE on the outcome columns (status, token counts, estimated cost, completion time) keyed by `provider_call_id` | E |
| `audit_events` | INSERT only | D, S, X, W, C |
| `repository_access_holds` | SELECT, INSERT; **no UPDATE or DELETE** | W, D, R |
| `embedding_models`, `provider_price_tables`, `installation_routes` (global) | SELECT | E, W |
| `webhook_deliveries` (global) | SELECT; column-limited UPDATE as in the global-table matrix | W |
| **None** | `users`, `user_sessions`, `organization_members`, `invitations`, `projects`, `project_members`, `project_repositories`, `conversations`, `messages`, `answer_citations`, `impact_reports`, `user_feedback`, `reconciler_cursors`, `reconciler_cycle_items`, `operator_audit_events` | — |

Column lists for `model_usage_events`, graph non-identity columns and `repository_summaries` are finalized in the migration that creates each table; the `delete_repository` cascade chain decides where DELETE is granted directly. The same explicit-inventory rule applies to `eeip_api`, `eeip_maintenance` and `eeip_operator`; the approved `eeip_lifecycle` grants (§3.8.3.1) are unchanged. A worker status-transition trigger (PN-2) is **not** part of v1.0 (§12.6).

Separating `eeip_api` from `eeip_worker` means API queries are always subject to the repository-scoped policy, whereas worker queries are not. This protects against API code paths that forget to set or apply the repository list. It does **not** stop code running as `eeip_api` from setting `app.repo_ids` to a wider list; see §3.8.4 for exactly what RLS does and does not protect against. `eeip_api` remains **not** a member of `eeip_worker`; its only role membership is the non-inheriting `eeip_lifecycle` grant (D38), which confers strictly less data access than `eeip_api` itself.

### 3.2 Snapshot model, indexing consistency and failure recovery

#### 3.2.1 Model

**[MVP]** One **active snapshot** per repository: the head of the default branch. File content is versioned by git blob SHA.

- `index_snapshots` records every build attempt for `(repository_id, commit_sha)` with its status and enrichment progress.
- `file_versions (repository_id, path, blob_sha)` is unique. Chunks, symbols, imports and file-derived graph edges hang off a file version.
- `repositories.active_snapshot_id` and `repositories.indexed_commit_sha` point to the published snapshot. A composite foreign key `(organization_id, id, active_snapshot_id, indexed_commit_sha) → index_snapshots (organization_id, repository_id, id, commit_sha)` makes it **impossible for the two columns to disagree** or point to another repository's snapshot.
- `file_versions.is_active = true` means "part of the active snapshot". A partial unique index on `(repository_id, path) WHERE is_active` guarantees one active version per path.

#### 3.2.2 Snapshot lifecycle

```mermaid
stateDiagram-v2
  [*] --> building: sync job claimed (base = indexed SHA, target = remote head read after claim)
  building --> published: publish gate passed, atomic switch
  building --> failed: unrecoverable error / max attempts
  building --> abandoned: repo revoked, deselected or superseded
  published --> superseded: newer snapshot published
  failed --> [*]
  abandoned --> [*]
  superseded --> [*]

  state published {
    [*] --> enrichment
    enrichment: embedding_status pending → partial → complete (or failed)
  }
```

#### 3.2.3 Publish gate

A snapshot is published only when **all** of the following are true for the target commit:

1. Every changed path was fetched and either excluded (with reason) or redacted, parsed (or fallback-chunked) and stored as an inactive file version with its chunks and symbols.
2. Imports, manifests and CODEOWNERS for changed files were extracted to rows, and **graph resolution** completed (imports of changed files, plus re-resolution of previously unresolved imports anywhere in the repository).
3. **Tree verification passed:** the job runs `git ls-tree -r <target_sha>` in the workspace, applies the same exclusion rules, and compares the resulting `(path, blob_sha)` set with the set of file versions that would be active after the switch. Any difference fails the build. This makes the citation invariant (§3.2.5) a checked property, not an assumption.
4. **Fencing and repository checks** (D14, §2.8.1 step 5): inside the publish transaction, after locking the job row and then the repository row (`FOR UPDATE`, fixed order, bounded `lock_timeout`), one statement verifies that the job's `lease_generation` is still the worker's, its status is `running`, `lease_expires_at > clock_timestamp()`, the repository is still `selected`/`ready`/`indexing` (not revoked or deselected) with `deletion_pending = false`, and `indexed_commit_sha` still equals the job's base SHA.

Embeddings are **not** part of the gate; they are enrichment after publish (§3.2.4).

```mermaid
sequenceDiagram
  participant W as sync worker
  participant P as PostgreSQL
  W->>P: UPSERT index_snapshots (building)
  W->>P: UPSERT inactive file_versions, symbols, code_chunks, file_imports for changed paths
  W->>P: graph resolution → UPSERT graph_nodes, graph_edges (tied to new file versions)
  W->>W: git ls-tree verification
  Note over W,P: queries still read the previous active snapshot
  W->>P: BEGIN
  W->>P: SELECT job FOR UPDATE, then SELECT repository FOR UPDATE (fixed order, lock_timeout)
  W->>P: verify generation, running, lease_expires_at > clock_timestamp(), repo status, base SHA
  W->>P: deactivate old versions of changed/deleted paths
  W->>P: activate new versions
  W->>P: UPDATE repositories SET active_snapshot_id, indexed_commit_sha, status='ready'
  W->>P: UPDATE index_snapshots SET status='published' (previous → superseded)
  W->>P: COMMIT
  W->>P: enqueue embed jobs for new chunks (embedding_status = pending)
```

Because file-derived graph edges reference their source file version, and "active" is defined through the file version, **the graph switches atomically with the code**: old edges from changed files stop being active in the same transaction that activates the new ones.

#### 3.2.4 Lexical search while embeddings are pending

- **Lexical search** (full-text + trigram) reads `code_chunks` of active file versions. It does not depend on embeddings, so new code is lexically searchable **as soon as the snapshot is published**.
- **Semantic search** joins `chunk_embeddings` (for the active embedding model) to active chunks. Chunks without an embedding yet are simply absent from the vector arm; they still appear in the lexical arm, and Reciprocal Rank Fusion handles a result present in only one list.
- **Unchanged files keep their embeddings** because chunks are keyed by blob, so after an incremental sync only the changed files' chunks are pending.
- **Transparency:** search, assistant and health responses report `embedding_coverage` (share of active chunks embedded with the active model). When coverage is below 1.0 the response sets `partial_semantic: true`; the UI shows "semantic results are still being prepared for N files".
- **Q&A while pending:** the assistant works with whatever evidence hybrid retrieval returns; citations are equally valid for lexically retrieved chunks.
- **Embedding model change:** the new model's embeddings are built in the background; the active model switches only when coverage reaches 100% (or by explicit admin action).

#### 3.2.5 Citation correctness

**Invariant:** for every active file version, its blob is exactly the content at `indexed_commit_sha` for that path (enforced by the publish gate's tree verification).

How a citation is guaranteed to resolve to the exact commit and file version:

1. Each retrieval statement returns, **for every row**, the chunk, its `file_version_id`, `blob_sha`, path, lines **and the repository's `indexed_commit_sha` read in the same statement**. MVCC gives each statement a consistent view, and publish is a single transaction, so the commit returned always matches the file version returned.
2. Retrieval for one request runs in a single `READ ONLY, REPEATABLE READ` transaction where practical, so all arms see the same snapshot. Even if arms run separately, per-row consistency (step 1) still holds.
3. `answer_citations` stores `commit_sha`, `file_version_id`, `blob_sha`, path and line range. The permalink always uses the commit SHA, never a branch.
4. The citation validator checks that cited lines lie within the chunk's range and that the chunk came from this request's evidence set.
5. Inactive file versions and their chunks are retained for a grace period (default 7 days, measured from `last_touched_at`, §2.8.2) before garbage collection, so recent citations can still show content inside EEIP. After GC, the permalink still resolves on GitHub unless history was rewritten.
6. **History rewrites:** if a force-push makes a cited commit unreachable, the UI shows "source commit no longer available on GitHub"; the citation is never silently re-pointed to a different commit.

#### 3.2.6 Failure recovery

| Failure | Behaviour | Effect on users |
|---|---|---|
| Fetch fails (network, auth, rate limit) | Retry with backoff + jitter; rate limits wait for reset; after max attempts snapshot `failed`, connector health shows actionable error | Previous snapshot keeps serving |
| Secret scanner error on a file | **Fail closed**: file excluded with `excluded_reason = scan_error`; never stored unredacted | File missing from index; visible in health report |
| Parser error or timeout on a file | Fall back to line chunking; `parse_status = fallback`; imports not extracted for that file | File searchable; its edges may be missing (reported) |
| DB error while storing chunks | Job retries; upserts reuse already-written inactive versions (keyed by blob) | None |
| Graph resolution fails | Retried with the job. If it still fails after max attempts, the snapshot is published with `graph_status = failed`; impact analysis and graph views for that repository show "dependency data incomplete for commit X" and impact reports carry a warning | Search and Q&A fresh; graph flagged |
| Tree verification mismatch | Snapshot `failed`; alert; previous snapshot stays active; the job is not retried automatically (indicates a bug) | Previous snapshot keeps serving |
| Worker crash mid-build | Heartbeats stop; lease expires; reconciler moves the job to `retry_wait` and increments `lease_generation`; another worker claims and re-runs it; inactive rows reused | Delay only |
| Worker crash mid-publish | Transaction rolls back; old snapshot remains active | None |
| Stale worker (lease expired, possibly not yet reclaimed) tries to publish | Fencing check after both locks fails (`lease_generation` or `lease_expires_at > clock_timestamp()`); rollback | None |
| Embedding provider down or failing | Post-publish; embed jobs retry; a reconciliation task finds active chunks without embeddings and re-enqueues; `embedding_status = failed` after max attempts with health warning | Lexical results complete; semantic partial (reported) |
| Repository revoked during build | The revocation transaction cancels and fences the sync job (generation + 1); its next fenced batch and its publish fail (§2.8.2); snapshot `abandoned`; `delete_repository` removes all rows, including inactive ones | Content never becomes visible; nothing is written after revocation |
| Orphaned rows from failed builds | Inactive file versions not referenced by an active snapshot are GC'd after the grace period | None |

### 3.3 Table specifications

Notation: **PK** primary key · **UQ** unique · **IDX** index · **FK** foreign key. **Column names are the physical schema names**: the tenant column is always `organization_id` (`org_id` appears in this document only as the API path parameter `{org_id}`, API JSON fields, and the `app.org_id` session setting). Composite FK notation `(organization_id, x_id) → t(organization_id, id)`. All FKs between tenant tables follow §3.8.

#### 3.3.1 Identity and tenancy

**`users`** (global — a user may belong to several organizations)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| email | citext | UQ |
| display_name | text | |
| password_hash | text NULL | Argon2id; NULL for GitHub-only accounts |
| github_user_id | bigint NULL | UQ |
| status | text | `active`, `disabled` |
| last_login_at | timestamptz NULL | |

**`user_sessions`** (global)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | FK → users ON DELETE CASCADE; IDX |
| token_hash | bytea | UQ; SHA-256 of opaque token |
| csrf_secret_hash | bytea | |
| expires_at, absolute_expires_at | timestamptz | |
| revoked_at | timestamptz NULL | |
| ip, user_agent | inet, text | |

**`organizations`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| name | text | |
| slug | citext | UQ |
| settings | jsonb | non-sensitive preferences |
| deleted_at | timestamptz NULL | |

**`organization_members`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| organization_id | uuid | FK → organizations |
| user_id | uuid | FK → users; IDX |
| role | text | CHECK in (`owner`, `admin`, `eng_lead`, `member`, `auditor`) |
| status | text | `active`, `suspended` |
| | | UQ (organization_id, user_id) — also the target of composite FKs from project/conversation tables |

**`invitations`**: id PK; organization_id FK; email citext (IDX organization_id, email); role; token_hash UQ; invited_by FK → users; expires_at, accepted_at, revoked_at.

**`projects`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, id) |
| organization_id | uuid | FK → organizations |
| name, description | text | |
| slug | citext | UQ (organization_id, slug) |

**`project_members`**

| Column | Type | Notes |
|---|---|---|
| organization_id | uuid | |
| project_id | uuid | FK (organization_id, project_id) → projects(organization_id, id) ON DELETE CASCADE |
| user_id | uuid | FK (organization_id, user_id) → organization_members(organization_id, user_id) **ON DELETE CASCADE** — a project member must be an org member; removing the member removes project access |
| project_role | text | `lead`, `member` |
| added_by | uuid | FK → users. When an Eng Lead creates a project, the server inserts their `project_role = 'lead'` row in the same transaction with `added_by` = the creator (creator-lead rule, D30). |
| | | PK (project_id, user_id); IDX (organization_id, user_id) |

**`project_repositories`**

| Column | Type | Notes |
|---|---|---|
| organization_id | uuid | |
| project_id | uuid | FK (organization_id, project_id) → projects(organization_id, id) ON DELETE CASCADE |
| repository_id | uuid | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE; IDX |
| assigned_by | uuid | FK → users (must be owner/admin at assignment time — enforced in app, audited) |
| assigned_at | timestamptz | |
| | | PK (project_id, repository_id) |

**`org_ai_settings`**

| Column | Type | Notes |
|---|---|---|
| organization_id | uuid | PK, FK → organizations |
| external_llm_allowed | boolean | default **false** |
| external_embeddings_allowed | boolean | default **false** |
| allowed_providers | text[] | |
| default_chat_model, default_embedding_model | text | |
| consented_by, consented_at | uuid, timestamptz | recorded consent |
| monthly_token_budget, monthly_cost_budget | bigint, numeric NULL | |
| per_user_daily_query_limit | int NULL | |

#### 3.3.2 Connector and source

**`repository_installations`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, id) |
| organization_id | uuid | FK → organizations |
| provider | text | `github` |
| external_installation_id | bigint | UQ (provider, external_installation_id) — one installation belongs to exactly one EEIP organization |
| account_login, account_type | text | |
| repository_selection | text | `all` / `selected` (as reported by GitHub) |
| granted_permissions | jsonb | as reported by GitHub; checked to be read-only |
| status | text | `active`, `suspended`, `removed` |
| suspended_at | timestamptz NULL | |
| removed_at | timestamptz NULL | v1.0: set when status becomes `removed`; cleanup retention predicate (§3.3.4) |
| state_observed_at | timestamptz NULL | v1.0: start time of the latest pull observation of installation state (App-JWT check, §2.8.6); same "pull observations only" rule as `repositories.metadata_observed_at` |
| created_by | uuid | FK → users |
| last_successful_sync_at | timestamptz NULL | |
| | | **v1.0 (W-13r):** FK (provider, external_installation_id, organization_id, id) → installation_routes(provider, external_installation_id, organization_id, installation_id) **ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY DEFERRED** — every installation has its own, organization-matching route (§3.3.4) |

**`repositories`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, id) |
| organization_id | uuid | FK → organizations |
| installation_id | uuid | FK (organization_id, installation_id) → repository_installations(organization_id, id) |
| provider | text | `github` |
| external_repo_id | bigint | UQ (organization_id, provider, external_repo_id) |
| full_name | text | trigram IDX |
| default_branch | text | |
| visibility | text | `public`, `private`, `internal` |
| is_archived | boolean | |
| status | text | §2.9; IDX (organization_id, status) |
| index_settings | jsonb | exclusion patterns, size limits |
| active_snapshot_id | uuid NULL | see composite FK below |
| indexed_commit_sha | text NULL | |
| last_synced_at | timestamptz NULL | |
| last_error_code, last_error_message | text NULL | |
| deletion_pending | boolean NOT NULL DEFAULT false | Set by the revocation/deselection transaction; cleared by `delete_repository` completion. Blocks selection, discovery changes and sync/embed writes (§2.8.2) |
| metadata_observed_at | timestamptz NULL | Start time of the latest applied **pull observation** (discovery listing, verification read or metadata fetch — v1.0; never webhook processing time); used by the observed-at guard (§2.8.2, §2.8.6) |
| hold_generation | bigint NOT NULL DEFAULT 0 | v1.0 (A4): incremented once per new hold source (§2.8.6) |
| hold_resolved_generation | bigint NOT NULL DEFAULT 0 | v1.0 (A4): highest generation resolved by a guarded release or confirmed revocation; CHECK `hold_order` (`hold_resolved_generation <= hold_generation`). Readable only when equal to `hold_generation` (§5.3.1) |
| hold_last_placed_at | timestamptz NULL | v1.0: time of the latest hold placement (R8, hold-age alert) |
| sync_request_generation | bigint NOT NULL DEFAULT 0 | D39: incremented by each API sync request (selection or manual reindex) |
| sync_handled_generation | bigint NOT NULL DEFAULT 0 | D39: highest request generation **materialized into a job** (not "indexing succeeded"); raised only with `GREATEST`. CHECK `sync_generation_order` (`sync_handled_generation <= sync_request_generation`) |
| sync_requested_at | timestamptz NULL | D39: time of the latest request (informational: age, alerting) |
| | | Partial IDX (organization_id, id) WHERE sync_request_generation > sync_handled_generation (R4); partial IDX (organization_id, id) WHERE status = 'ready' AND deletion_pending = false (R2); partial IDX (organization_id, id) WHERE hold_generation > hold_resolved_generation (R8, v1.0) |
| deleted_at | timestamptz NULL | |
| | | FK (organization_id, id, active_snapshot_id, indexed_commit_sha) → index_snapshots(organization_id, repository_id, id, commit_sha), DEFERRABLE INITIALLY DEFERRED; CHECK ((active_snapshot_id IS NULL) = (indexed_commit_sha IS NULL)) |

**`index_snapshots`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| organization_id, repository_id | uuid | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE |
| commit_sha | text | UQ (repository_id, commit_sha) — retries reuse the row |
| base_commit_sha | text NULL | NULL for full index |
| trigger | text | `initial`, `webhook`, `manual`, `schedule` |
| status | text | `building`, `published`, `failed`, `abandoned`, `superseded` |
| graph_status | text | `complete`, `failed` |
| embedding_status | text | `pending`, `partial`, `complete`, `failed` |
| embedding_model_id | uuid NULL | FK → embedding_models |
| stats | jsonb | files changed/excluded/fallback, chunks, durations |
| indexing_version | text | pipeline version |
| error_code, error_message | text NULL | |
| created_at, published_at | timestamptz | |
| | | UQ (organization_id, repository_id, id, commit_sha) — target of the repositories FK; IDX (repository_id, created_at DESC) |

**`branches`**: id PK; organization_id, repository_id with FK (organization_id, repository_id) → repositories; name (UQ repository_id, name); head_sha; is_default.

**`commits`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, repository_id, id) |
| organization_id, repository_id | uuid | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE |
| sha | text | UQ (repository_id, sha) |
| parent_shas | text[] | |
| author_login, author_name, author_email | text NULL | PII — retention applies |
| committed_at | timestamptz | IDX (repository_id, committed_at DESC) |
| message | text | redacted; untrusted |

**`commit_files`**

| Column | Type | Notes |
|---|---|---|
| organization_id, repository_id | uuid | |
| commit_id | uuid | FK (organization_id, repository_id, commit_id) → commits(organization_id, repository_id, id) ON DELETE CASCADE |
| path | text | IDX (repository_id, path, commit_id) |
| change_type | text | `added`, `modified`, `deleted`, `renamed` |
| additions, deletions | int | |
| | | PK (commit_id, path) |

**`file_versions`** (the spec's `files`)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, repository_id, id) |
| organization_id, repository_id | uuid | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE |
| path | text | trigram IDX |
| blob_sha | text | UQ (repository_id, path, blob_sha) |
| language | text NULL | |
| size_bytes, line_count | int | |
| is_active | boolean | partial UQ (repository_id, path) WHERE is_active |
| parse_status | text | `parsed`, `fallback`, `not_applicable`, `excluded` |
| excluded_reason | text NULL | `binary`, `vendor`, `generated`, `too_large`, `ignored_pattern`, `credential_file`, `scan_error`, … |
| first_seen_snapshot_id | uuid | FK (organization_id, repository_id, first_seen_snapshot_id) → index_snapshots(organization_id, repository_id, id) — requires UQ (organization_id, repository_id, id) on index_snapshots |
| deactivated_at | timestamptz NULL | Informational: when the version left the active snapshot |
| last_touched_at | timestamptz NOT NULL | Set to `clock_timestamp()` by every sync upsert and by publish deactivation; GC deletes inactive versions only when `last_touched_at` is older than the grace period (§2.8.2) |
| parser_version | text | |

**`symbols`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, repository_id, id) |
| organization_id, repository_id | uuid | |
| file_version_id | uuid | FK (organization_id, repository_id, file_version_id) → file_versions(organization_id, repository_id, id) ON DELETE CASCADE |
| name | text | IDX (repository_id, name) |
| qualified_name | text | trigram IDX |
| kind | text | `function`, `method`, `class`, `interface`, `module`, … |
| parent_symbol_id | uuid NULL | FK (organization_id, repository_id, parent_symbol_id) → symbols(organization_id, repository_id, id) ON DELETE CASCADE |
| start_line, end_line | int | |
| signature | text NULL | |
| complexity | int NULL | where supported |

**`code_chunks`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, repository_id, id) |
| organization_id, repository_id | uuid | IDX (repository_id) |
| file_version_id | uuid | FK (organization_id, repository_id, file_version_id) → file_versions(organization_id, repository_id, id) ON DELETE CASCADE |
| chunk_index | int | UQ (file_version_id, chunk_index) |
| chunk_kind | text | `function`, `class`, `method_group`, `module_preamble`, `markdown_section`, `lines` |
| symbol_id | uuid NULL | FK (organization_id, repository_id, symbol_id) → symbols(organization_id, repository_id, id) ON DELETE SET NULL (symbol_id) [Verify column-list form on chosen PostgreSQL version] |
| language | text | |
| start_line, end_line | int | CHECK (1 ≤ start_line ≤ end_line) |
| content | text | **redacted** text only |
| content_sha256 | bytea | |
| search_doc | tsvector | generated from identifier-split text; GIN IDX |
| token_count, redaction_count | int | |

**`file_imports`** (raw imports extracted during parsing; input to graph resolution)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| organization_id, repository_id | uuid | |
| file_version_id | uuid | FK (organization_id, repository_id, file_version_id) → file_versions(organization_id, repository_id, id) ON DELETE CASCADE |
| specifier | text | e.g. `..utils.auth`, `@/lib/api`, `github.com/acme/x/pkg` |
| imported_names | text[] NULL | |
| line | int | evidence |
| resolution | text | `resolved`, `unresolved`, `external` |
| | | IDX (repository_id, resolution) |

**`embedding_models`** (global, no RLS, no tenant content)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| provider, model_name, version | text | UQ (provider, model_name, version) |
| dimensions | int | Must equal the `vector(D)` dimension of `chunk_embeddings` |
| is_active | boolean | The model used for query and chunk embeddings; partial UQ on `(is_active) WHERE is_active` (at most one active model) |
| created_at | timestamptz | |

Access (§3.1): `eeip_api` and `eeip_worker` have SELECT only; rows are managed only by migrations/seed data. Referenced by single-column FKs from `chunk_embeddings`, `index_snapshots` and `ingestion_jobs` (allowed for global tables).

**`chunk_embeddings`**

| Column | Type | Notes |
|---|---|---|
| chunk_id | uuid | |
| embedding_model_id | uuid | FK → embedding_models (global) |
| organization_id, repository_id | uuid | IDX (repository_id) |
| embedding | vector(D) | HNSW IDX (`vector_cosine_ops`); D fixed after benchmark (M6) |
| | | PK (chunk_id, embedding_model_id); FK (organization_id, repository_id, chunk_id) → code_chunks(organization_id, repository_id, id) ON DELETE CASCADE |

**`codeowners_rules`**: id PK; organization_id, repository_id; file_version_id with FK (organization_id, repository_id, file_version_id) → file_versions ON DELETE CASCADE (the CODEOWNERS file it came from); pattern; owners text[]; line_no.

**`secret_findings`** — metadata only, **never the secret value**: id PK; organization_id, repository_id; file_version_id with composite FK as above; rule_id; start_line, end_line; fingerprint_hash (keyed, non-reversible).

#### 3.3.3 Graph

**`graph_nodes`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK; UQ (organization_id, id) |
| organization_id | uuid NOT NULL | FK → organizations(id) |
| repository_id | uuid NULL | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE; NULL only for organization-scoped nodes |
| scope_type | text NOT NULL | **Explicit scope discriminator:** `repository` or `organization`. CHECK (scope_type IN ('repository','organization')) |
| scope_key | uuid NOT NULL | The ID of the scope: `repository_id` when `scope_type = 'repository'`, `organization_id` when `scope_type = 'organization'`. Non-null so that edges can reference a node's scope through a composite FK that `MATCH SIMPLE` always checks (a nullable FK column would let it skip the check). |
| service_id | uuid NULL | FK (organization_id, service_id) → services(organization_id, id) ON DELETE CASCADE |
| node_type | text NOT NULL | Repository-scoped: `repository`, `file`, `symbol`, `unresolved_module`, `commit`, `owner`. Organization-scoped: `package`, `service`. [Future] `pull_request`, `jira_issue`, `api_endpoint` |
| natural_key | text NOT NULL | e.g. `file:{path}`, `symbol:{qualified_name}`, `owner:@acme/auth-team`, `package:npm:react` |
| display_label, metadata, updated_at | text, jsonb, timestamptz | The **only mutable** columns (presentation and non-identity attributes) |
| | | CHECK `node_scope` (below); UQ (organization_id, scope_type, scope_key, node_type, natural_key); UQ (organization_id, scope_type, scope_key, node_type, id) — target of the edge FKs |

```sql
CONSTRAINT node_scope CHECK (
     ( scope_type = 'repository'
       AND repository_id IS NOT NULL
       AND scope_key = repository_id
       AND service_id IS NULL
       AND node_type IN ('repository','file','symbol','unresolved_module','commit','owner') )
  OR ( scope_type = 'organization'
       AND repository_id IS NULL
       AND scope_key = organization_id
       AND node_type IN ('package','service')
       AND (service_id IS NOT NULL) = (node_type = 'service') )
)
```

Scope identity is decided by `scope_type`, **not** by assuming that repository UUIDs and organization UUIDs never coincide. Even if a repository's ID were equal to its organization's ID, a repository-scoped node and an organization-scoped node would still differ in `scope_type`, and every constraint below compares `scope_type` as well as `scope_key`.

**Node identity is immutable.** The identity columns of a node — `id`, `organization_id`, `repository_id`, `scope_type`, `scope_key`, `node_type`, `service_id`, `natural_key` — never change after insert. A node whose identity would change is **deleted and re-created** (its edges are removed by `ON DELETE CASCADE` and re-derived by graph resolution in the same publish transaction). Enforcement, in three layers, independent of whether the node has edges:

| Layer | Mechanism | Applies to | Covers nodes without edges? |
|---|---|---|---|
| 1 · Column privileges | `eeip_api` and `eeip_worker` are granted `UPDATE` **only** on `display_label`, `metadata`, `updated_at`; no `UPDATE` privilege on identity columns | Application roles | Yes |
| 2 · Trigger | `BEFORE UPDATE` trigger `graph_nodes_identity_immutable` raises an error if any identity column differs between `OLD` and `NEW` (`IS DISTINCT FROM`) | **All roles while the trigger is enabled**, including `eeip_maintenance` and the table owner | Yes |
| 3 · Foreign keys | Edge FKs to `graph_nodes` are declared `ON UPDATE NO ACTION` (never `ON UPDATE CASCADE`), so changing a referenced identity value fails while edges exist | All roles | No — backstop for referenced nodes only |

The trigger rejects identity changes for all roles while enabled, including the maintenance role and table owner. Disabling it requires table ownership (`eeip_migrator`) and is restricted to a reviewed migration.

**Edge identity is immutable as well.** The immutable identity columns of `graph_edges` are:

- `id` (primary key)
- `organization_id`
- `repository_id`
- all source and destination endpoint identity columns: `src_node_id`, `src_scope_type`, `src_scope_key`, `src_node_type`, `dst_node_id`, `dst_scope_type`, `dst_scope_key`, `dst_node_type`
- `source_file_version_id`
- `edge_type`
- `extraction_method`

They are protected by the same pattern as nodes: `eeip_api` and `eeip_worker` are granted `UPDATE` **only** on the non-identity columns `is_verified`, `confidence`, `evidence`, `commit_sha` and `last_verified_at`; and a `BEFORE UPDATE` trigger `graph_edges_identity_immutable` rejects any change to the identity columns above for all roles while enabled, including the maintenance role and table owner (disabling it requires table ownership and is restricted to a reviewed migration). An edge identity change always uses **delete-and-recreate, never `UPDATE`**.

v0.1 had a polymorphic `ref_id` column that the database could not enforce; it is removed. File and symbol nodes are identified by repository + path/qualified name, which is stable across file versions; the current file version is found through `file_versions (repository_id, path) WHERE is_active`. **`owner` nodes are repository-scoped** (one per CODEOWNERS owner per repository), so ownership never becomes a cross-repository hub; "what does team X own across repositories" is answered from `codeowners_rules` with the normal repository authorization.

**`graph_edges`** (the spec's `dependency_edges`)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| organization_id | uuid NOT NULL | FK → organizations(id) |
| repository_id | uuid NOT NULL | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE — the repository where the evidence lives |
| src_node_id, src_scope_type, src_scope_key, src_node_type | uuid, text, uuid, text — all NOT NULL | FK (organization_id, src_scope_type, src_scope_key, src_node_type, src_node_id) → graph_nodes(organization_id, scope_type, scope_key, node_type, id) ON DELETE CASCADE; IDX (src_node_id, edge_type) |
| dst_node_id, dst_scope_type, dst_scope_key, dst_node_type | uuid, text, uuid, text — all NOT NULL | FK (organization_id, dst_scope_type, dst_scope_key, dst_node_type, dst_node_id) → graph_nodes(organization_id, scope_type, scope_key, node_type, id) ON DELETE CASCADE; IDX (dst_node_id, edge_type) |
| source_file_version_id | uuid NULL | FK (organization_id, repository_id, source_file_version_id) → file_versions(organization_id, repository_id, id) ON DELETE CASCADE |
| edge_type | text | `CONTAINS`, `IMPORTS`, `CALLS`, `DEPENDS_ON`, `OWNED_BY`, `MODIFIED_IN`; [Future] `IMPLEMENTS`, `CALLS_API` |
| extraction_method | text | `structural`, `tree_sitter`, `manifest`, `codeowners`, `git_history`, `heuristic`; [Future] `manual`, `llm_inferred` (not written in MVP) |
| is_verified | boolean | CHECK (extraction_method NOT IN ('llm_inferred','heuristic') OR NOT is_verified) |
| confidence | numeric(3,2) | CHECK 0–1 |
| evidence | jsonb | `{path, start_line, end_line, blob_sha}` |
| commit_sha | text | |
| last_verified_at | timestamptz | |
| | | CHECK `edge_shape` and CHECK `file_derived` (below); UQ (source_file_version_id, src_node_id, dst_node_id, edge_type, extraction_method) with NULLS NOT DISTINCT [Verify] or partial unique indexes |

The endpoint scope-type, scope-key and node-type columns on the edge are copies, but the composite FKs make them **provably equal** to the referenced node's real values. The CHECK constraints below can therefore reason about both endpoints without triggers.

**Allowed edge shapes (MVP)** — enforced by CHECK `edge_shape`:

| edge_type | Source node (scope · type) | Destination node (scope · type) | Extraction method |
|---|---|---|---|
| CONTAINS | repository · `repository` | same repository · `file` | `structural` |
| CONTAINS | repository · `file` | same repository · `symbol` | `structural` |
| IMPORTS | repository · `file` | same repository · `file` or `unresolved_module` | `tree_sitter` |
| CALLS | repository · `symbol` | same repository · `symbol` | `heuristic` only (D11) |
| OWNED_BY | repository · `file` | same repository · `owner` | `codeowners` |
| MODIFIED_IN | repository · `file` | same repository · `commit` | `git_history` |
| **DEPENDS_ON** | repository · `repository` | **organization** · `package` | `manifest` |

`DEPENDS_ON → package` is the **only** edge that leaves its repository, and it can only land on an organization-scoped `package` node. Organization-scoped nodes can never be an edge source, and `service` nodes cannot be an edge endpoint at all in MVP; repository ↔ service relationships stay in `service_mappings`.

```sql
CONSTRAINT edge_shape CHECK (
  -- every edge starts at a repository-scoped node in the repository that holds its evidence
  src_scope_type = 'repository' AND src_scope_key = repository_id
  AND (
    -- same-repository shapes
    ( dst_scope_type = 'repository' AND dst_scope_key = repository_id AND (
         (edge_type = 'CONTAINS'    AND src_node_type = 'repository' AND dst_node_type = 'file'   AND extraction_method = 'structural')
      OR (edge_type = 'CONTAINS'    AND src_node_type = 'file'       AND dst_node_type = 'symbol' AND extraction_method = 'structural')
      OR (edge_type = 'IMPORTS'     AND src_node_type = 'file'       AND dst_node_type IN ('file','unresolved_module') AND extraction_method = 'tree_sitter')
      OR (edge_type = 'CALLS'       AND src_node_type = 'symbol'     AND dst_node_type = 'symbol' AND extraction_method = 'heuristic')
      OR (edge_type = 'OWNED_BY'    AND src_node_type = 'file'       AND dst_node_type = 'owner'  AND extraction_method = 'codeowners')
      OR (edge_type = 'MODIFIED_IN' AND src_node_type = 'file'       AND dst_node_type = 'commit' AND extraction_method = 'git_history')
    ))
    -- the single cross-repository shape
    OR ( dst_scope_type = 'organization' AND dst_scope_key = organization_id
         AND edge_type = 'DEPENDS_ON' AND src_node_type = 'repository'
         AND dst_node_type = 'package' AND extraction_method = 'manifest' )
  )
),

-- everything except git history is tied to a source file version
CONSTRAINT file_derived CHECK ((extraction_method = 'git_history') = (source_file_version_id IS NULL))
```

**Worked examples** (organization `O`, repositories `A` and `B`):

| Edge | Endpoint values | Result |
|---|---|---|
| `A:file auth.py` IMPORTS `A:file tokens.py` | src (repository, A, file), dst (repository, A, file), `repository_id = A` | Accepted |
| `A:repository` DEPENDS_ON `O:package npm:react` | src (repository, A, repository), dst (organization, O, package), `repository_id = A` | Accepted |
| `B:repository` DEPENDS_ON the same `O:package npm:react` | src (repository, B, repository), dst (organization, O, package), `repository_id = B` | Accepted — the package node is shared; each edge belongs to its own repository |
| `A:file auth.py` IMPORTS `B:file tokens.py` | dst (repository, B, file) with `repository_id = A` | **Rejected** — destination scope key ≠ edge repository |
| `A:repository` DEPENDS_ON `O:service payments` | dst node type `service` | **Rejected** — only `package` allowed |
| `A:file` IMPORTS `O:package npm:react` | organization-scoped destination on an `IMPORTS` edge | **Rejected** |
| `O:package` DEPENDS_ON anything | source scope type `organization` | **Rejected** |
| `A:repository` DEPENDS_ON a node in repository `X` whose ID equals `O`'s ID | dst (repository, X, …): scope type is `repository`, so the cross-repository branch (which requires `organization`) does not apply, and the same-repository branch fails because X ≠ A | **Rejected** — scope identity does not depend on UUIDs being distinct |

**Active edge:** `source_file_version_id` refers to an active file version (or the edge is a `git_history` edge whose source file node maps to an active file version). This ties the graph to the snapshot (§3.2.3). Graph integrity rules and traversal authorization: §3.8.6.

**`services`**: id PK, UQ (organization_id, id); organization_id NOT NULL; name (UQ organization_id, name); description.
**`service_mappings`**: id PK; organization_id NOT NULL; service_id with FK (organization_id, service_id) → services(organization_id, id); repository_id with FK (organization_id, repository_id) → repositories(organization_id, id); path_glob. Each mapping row belongs to exactly one repository and is subject to the repository-scoped policy and repository authorization like any other repository-scoped row.

#### 3.3.4 Jobs and sync

**`webhook_deliveries`** (global; organization resolved by the worker)

| Column | Type | Notes |
|---|---|---|
| delivery_id | text | PK (`X-GitHub-Delivery`) — delivery-ID idempotency |
| event, action | text | |
| installation_external_id | bigint NULL | |
| event_data | jsonb | **Minimal fields extracted after HMAC verification** (repository external IDs, ref, after-SHA, visibility, action). The raw payload — which may contain commit messages — is **not stored** |
| organization_id | uuid NULL | Set by the worker after routing; no FK (global table) |
| status | text | `received`, `processing`, `retry_wait`, `unrouted`, `processed`, `ignored`, `failed` (CHECK; `retry_wait` added in v1.0). Terminal: `processed`, `ignored`, `failed` |
| attempts | int NOT NULL DEFAULT 0 | Incremented by each claim (TX-B); bounded by `:max_attempts` |
| received_at, processed_at | timestamptz | `received_at` DEFAULT `clock_timestamp()` |
| effect_class | text NOT NULL | v1.0 (W-2r): `revocation`, `grant`, `metadata`, `push`, `other` — set once by the API from `(event, action)`; never updatable |
| claim_generation | bigint NOT NULL DEFAULT 0 | v1.0 (W-1): fencing token, + 1 per claim |
| lease_expires_at | timestamptz NULL | v1.0: set at claim, cleared when the claim ends. CHECK: `status = 'processing'` ⇒ NOT NULL |
| first_claimed_at | timestamptz NULL | v1.0: T1 for revocation-latency measurement (§5.3.7) |
| processing_stage | text NULL | v1.0: `verifying` after TX-C1 has placed holds (§4.1.1) |
| next_attempt_at | timestamptz NULL | v1.0: earliest re-claim for `retry_wait` / `unrouted` |
| dispatched_at | timestamptz NOT NULL | v1.0 (W-3): last enqueue (receipt, retry, sweep or replay); drives the sweep and its fairness |
| last_error_code | text NULL | v1.0: sanitized code only — no exception text, no payload |
| failed_at | timestamptz NULL | v1.0. CHECK: `status = 'failed'` ⇒ NOT NULL |
| replay_count | int NOT NULL DEFAULT 0 | v1.0 (W-5): changed only by operator replay (§4.1.2) |
| compensation_state | text NOT NULL DEFAULT `'not_required'` | v1.0 (W-2r): `not_required`, `pending`, `done`, `unroutable` |
| compensation_dispatched_at, compensated_at, alerted_at | timestamptz NULL | v1.0 (W-2r) |
| | | v1.0 indexes: partial IDX (dispatched_at) WHERE status IN ('received','processing','retry_wait','unrouted') (sweep); partial IDX (failed_at) WHERE status = 'failed' (alerting, replay listing); partial IDX (received_at) WHERE status IN ('processed','ignored') (retention); partial IDX (installation_external_id) WHERE status IN ('received','processing','retry_wait','unrouted') OR compensation_state = 'pending' OR status IN ('failed','ignored') (installation-cleanup predicate, W-13c) |

Retention (W-6, v1.0): **terminal rows only** — `processed` and `ignored` after a short period (e.g. 7 days), `failed` after a longer period (e.g. 30 days) so it can still be replayed; a non-terminal row is never deleted. Deleted by `eeip_maintenance`.

**`installation_routes`** (global routing table — D37)

| Column | Type | Notes |
|---|---|---|
| provider | text | PK part (`github`) |
| external_installation_id | bigint | PK part — UQ (provider, external_installation_id) |
| organization_id | uuid NOT NULL | FK → organizations(id) ON DELETE CASCADE |
| installation_id | uuid NOT NULL | FK (organization_id, installation_id) → repository_installations(organization_id, id) ON DELETE CASCADE (not deferrable) |
| created_at | timestamptz | |
| | | v1.0 (W-13r): UQ (provider, external_installation_id, organization_id, installation_id), not deferrable — target of the installation → route FK |

- Contains no tenant content: it maps a GitHub installation to its EEIP organization so the worker can set `app.org_id` before reading any tenant table.
- **Write permissions:** `eeip_api` INSERT only, in the install-callback transaction that creates the `repository_installations` row (after `state` and installation-ownership verification); no UPDATE or DELETE by application roles. `eeip_worker` SELECT only. **v1.0 (W-13r):** `eeip_maintenance` no longer has DELETE; routes are removed only by the cascade from `repository_installations`.
- **Lifecycle:** the route is kept while the `repository_installations` row exists (including status `removed`), so late webhooks for an uninstalled installation still route and are processed idempotently. Because `(provider, external_installation_id)` is unique, an installation can never be routed to two organizations.

**Routing invariant (W-13r — Approved, v1.0).** *I-R: every repository is routable — if a delivery's installation has no route, no repository row references that installation.* It is enforced by a chain of foreign keys:

| Link | Mechanism |
|---|---|
| `repositories` → `repository_installations` | Existing composite FK, `NO ACTION`: an installation row cannot be deleted while any repository row (including status `deleted`) references it |
| `repository_installations` → `installation_routes` | New FK `(provider, external_installation_id, organization_id, id)` → `(provider, external_installation_id, organization_id, installation_id)`, **`NO ACTION`, `DEFERRABLE INITIALLY DEFERRED`** (PostgreSQL never defers `RESTRICT`; deferrable `NO ACTION` is the correct form) |
| `installation_routes` → `repository_installations` | Existing FK `(organization_id, installation_id)`, `ON DELETE CASCADE`, not deferrable |

Together the route and installation FKs make each route and installation a **mutually matching, organization-bound pair**: an installation of organization A cannot reference a route of organization B, and a route cannot point at another organization's installation.

**Creation** (install callback, `eeip_api`, unchanged privileges):

```sql
BEGIN;                                              -- after state and ownership verification
SET LOCAL app.org_id = :org;
INSERT INTO repository_installations (id, organization_id, provider, external_installation_id, status, …)
VALUES (:inst, :org, 'github', :ext, 'active', …);  -- installation → route check deferred to commit
INSERT INTO installation_routes (provider, external_installation_id, organization_id, installation_id, created_at)
VALUES ('github', :ext, :org, :inst, clock_timestamp());  -- route → installation checked now: passes
-- audit event (D31)
COMMIT;                                             -- deferred check passes
```

Inserting the route first fails immediately (its installation does not exist yet); inserting only the installation fails at commit.

**Initial discovery hand-off (DD-1 — M3 prerequisite decision, pending; clarification recorded in v1.0).** The callback runs as `eeip_api`, which cannot insert `discover` rows (`repo_scope_api` applies to `ingestion_jobs`, and `discover` rows have no `repository_id`), and an enqueue after commit can be lost if the API process crashes. The discovery request must therefore be **durable in the same transaction** and **materialized by `eeip_worker`**. Recommended mechanism — the approved D39 pattern applied to installations; **D35-A1 is unchanged**:

1. **Durable request (API, same transaction as the installation and route):** `repository_installations` gains `discovery_request_generation` and `discovery_handled_generation` (bigint, default 0, CHECK handled ≤ request); the callback inserts the installation with `discovery_request_generation = 1`. The request commits with the installation or not at all.
2. **Hint after commit:** the API enqueues `materialize_discovery_request(organization_id, installation_id)` — identifiers only (G1). A lost hint loses nothing, because the request is in PostgreSQL.
3. **Materialization (`eeip_worker`, organization RLS, conditional statements):** read the generations without a lock; if `request > handled` and the installation is `active`, run the **unchanged D35-A1 shared statement** (`INSERT … ON CONFLICT DO NOTHING`, key `discover-request:<installation_id>:<g>`) — a pending discover job already covers the request, and during a running discovery a follow-up pending job is created; then `discovery_handled_generation = GREATEST(discovery_handled_generation, :g)`. As in D39, *handled* means *materialized*, not *succeeded*; duplicate or late hints have no extra effect.
4. **Recovery if the API crashes after commit and before enqueue** — one of the following must be chosen before M3:
   - **DD-1a (recommended):** a reconciler **R9 "discovery request"** under D40 mechanics (predicate `discovery_request_generation > discovery_handled_generation`, partial index, column-limited maintenance SELECT, own lock id), which requires creating `eeip_scheduler`, `eeip_maintenance` and the D40 bookkeeping tables in **M3 instead of M4** (a change to the X-9 staging and the §7 plan). Recovery is automatic.
   - **DD-1b (interim):** at M3 the API re-enqueues the hint whenever an Owner/Admin opens connector health while the request is outstanding (health shows "discovery requested, not started"); R9 follows in M4 with the other D40 reconcilers. Recovery depends on an admin visit until M4.
5. **Security note:** a lost or delayed initial discovery cannot expose content — no repository row exists for the installation until discovery runs — so the gap is one of availability, not access.

Until DD-1 is decided, no schema, privilege or reconciler change above is part of the approved design. On approval: the two columns join `repository_installations`, `eeip_api` keeps INSERT on them through the callback, and `eeip_worker` gets UPDATE on `discovery_handled_generation` in the PN-1 inventory. **Tests to add with DD-1:** API crash simulated between commit and enqueue → recovery path materializes exactly one discover job; duplicate and late hints → one job; request while a discovery is running → follow-up pending job (D35-A1); older materializer cannot lower `discovery_handled_generation`; installation removed before materialization → request dropped (handled raised, no job).

**Cleanup** — never a direct route delete. Maintenance discovers candidate installations (`status = 'removed'`, `removed_at` older than the installation retention; D40 mechanics, column-limited SELECT); a per-organization `eeip_worker` task performs:

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
SET LOCAL app.org_id = :org;
SELECT eeip_route_lock('exclusive', 'github', :ext);  -- (1) waits for every in-flight receipt or replay
SELECT 1 FROM repository_installations                -- (2) lock order: advisory lock → installation row
WHERE  organization_id = :org AND id = :inst AND external_installation_id = :ext
  AND  status = 'removed' AND removed_at < clock_timestamp() - :installation_retention
FOR UPDATE;                                           --     0 rows → ROLLBACK
SELECT EXISTS (                                       -- (3) new statement → fresh snapshot
  SELECT 1 FROM webhook_deliveries d
  WHERE  d.installation_external_id = :ext
    AND (   d.status IN ('received','processing','retry_wait','unrouted')
         OR d.compensation_state = 'pending'
         OR (d.status IN ('failed','ignored')
             AND d.received_at > clock_timestamp() - :replay_window
             AND d.replay_count < :max_replays))
) AS outstanding;                                     --     true → ROLLBACK; retried next cycle
DELETE FROM repository_installations WHERE organization_id = :org AND id = :inst;
-- (4) repositories FK fails if any repository row references :inst → ROLLBACK
-- (5) otherwise the route is deleted by CASCADE in the same statement; the deferred check passes
-- system audit event (D31)
COMMIT;
```

`eeip_worker` holds DELETE on `repository_installations` through a command-specific policy allowing only `status = 'removed'` rows; the cascade into the global routes table needs no worker grant (referential actions run with the table owner's rights [Verify]). A removed installation persists as long as any repository row references it.

**Receipt, replay and cleanup serialization (W-13c — Approved, v1.0).** All three use one registry helper, `eeip_route_lock(mode, provider, external_installation_id)`, in namespace `ns_route` with key `(hashtextextended(provider || ':' || external_installation_id::text, 0) & 2147483647)::int4` — a stable hash is needed only on one server because the locks are transaction-scoped; collisions cause only extra waiting. TX-A (receipt) and TX-F (replay) take the **shared** lock; cleanup takes the **exclusive** lock. Deliveries without an installation ID (e.g. `ping`) take no lock and always end `ignored`. A lint rule forbids any other key derivation or direct `pg_advisory*` call.

- **Guarantee G-R:** a route is never removed while any delivery for its installation is outstanding, owes compensation or can still be replayed. A receipt that acquires the shared lock first makes cleanup's fresh-snapshot predicate see its row; a receipt that waits behind cleanup is accepted after cleanup has proven, through the repositories FK, that no repository references the installation.
- **A delivery accepted after cleanup** follows the D37 unrouted path (`unrouted` → `ignored`, alert, `compensation_state = 'not_required'`): routing is the first step after the claim check, `app.org_id` is never set, and no job, hold, audit event or repository association can result — any tenant insert would fail `org_isolation` `WITH CHECK`, a `discover` job needs the deleted installation (FK), and `sync`/`embed`/`delete_repository` jobs need a repository (`job_scope` + FK). TX-H is never dispatched for it (it requires `failed` + `pending`).
- **R7 integrity reconciler** (optional W-13b) is **not** part of v1.0: with these FKs the invariant can only be broken by superuser action.

**Tests (W-13r, W-13c):**

| # | Test | Expected |
|---|---|---|
| FK-1 | Insert installation, then route, commit | Succeeds |
| FK-2 | Insert route first | Fails immediately (route → installation FK); transaction rolls back |
| FK-3 | Insert installation only, commit | Fails at commit (deferred check) |
| FK-4 | Installation, then a route with another `organization_id` or `installation_id` | Route insert fails immediately, or commit fails |
| FK-5 | `SET CONSTRAINTS … IMMEDIATE` after inserting the installation only | Fails at that statement |
| FK-6 | Direct `DELETE` of a route while its installation exists | Fails at commit (deferred `NO ACTION`); privilege also absent |
| FK-7 | Delete an installation still referenced by a repository row (incl. a `deleted` one) | Fails (repositories FK); route intact |
| FK-8 | Delete an unreferenced `removed` installation | Route cascaded in the same statement; deferred check passes; audit written |
| FK-9 | `eeip_worker` deletes an `active` installation | Blocked by policy |
| RT-1 | After cleanup: signed `installation_repositories.removed`, `.added`, `repository.deleted`, `installation.deleted` and `push` deliveries, then an operator replay of one | Each ends `ignored` with `compensation_state = 'not_required'` and `organization_id` NULL; no change in row counts of `ingestion_jobs`, `repositories`, `repository_installations`, `repository_access_holds`, `audit_events`, `connector_sync_runs`; broker sees only `process_webhook` for those IDs; `app.org_id` never set |
| RT-2 | Same, with a test hook forcing a tenant write without `app.org_id` | Zero rows; row-count assertion fails |
| RT-3 | Duplicate delivery ID against `processed`, `ignored` and `failed` rows | Row unchanged (all columns compared); no enqueue; 202 |
| RT-4 | Duplicate ID after retention removed the original | New row; outcome decided by verification; no duplicate audit event or deletion job |
| RT-5 | Concurrent identical inserts | Exactly one row; one enqueue |
| RT-6 | Key equality | TX-A, TX-F and cleanup on one installation show identical `(classid, objid, objsubid = 2)` in `pg_locks`; lint rejects other derivations |
| RT-7 | Interleavings via barriers: receipt-before-cleanup, cleanup-before-receipt, replay-before-cleanup | Cleanup rolls back when a receipt or replay holds the shared lock first; a waiting receipt after cleanup follows RT-1 |
| RT-8 | Each clause of the outstanding predicate alone | Blocks cleanup; cleanup succeeds only after the replay window expires |

**`connector_sync_runs`**: id PK; organization_id; installation_id FK (organization_id, installation_id) → repository_installations; repository_id NULL with FK (organization_id, repository_id) → repositories; trigger; status; from_sha, to_sha; stats jsonb; rate_limit_remaining; error_code, error_message; started_at, finished_at. IDX (organization_id, installation_id, started_at DESC).

**`ingestion_jobs`**

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| organization_id | uuid NOT NULL | FK → organizations(id) |
| repository_id | uuid NULL | **NULL only for `discover`** (D35). FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE |
| installation_id | uuid NULL | **Required for `discover`, forbidden otherwise** (D35). FK (organization_id, installation_id) → repository_installations(organization_id, id) ON DELETE CASCADE |
| snapshot_id | uuid NULL | FK (organization_id, repository_id, snapshot_id) → index_snapshots(organization_id, repository_id, id) |
| embedding_model_id | uuid NULL | **Required for `embed`, forbidden otherwise** (D35). FK → embedding_models(id) (global table) |
| sync_run_id | uuid NULL | FK (organization_id, sync_run_id) → connector_sync_runs(organization_id, id) |
| job_type | text | Exactly `discover`, `sync`, `embed`, `delete_repository` (CHECK `job_type_valid`); a new job type requires a migration and a `job_scope` rule |
| idempotency_key | text | UQ |
| status | text | `queued`, `running`, `retry_wait`, `succeeded`, `failed`, `cancelled` (§2.8) |
| target_commit_sha | text NULL | **Lower bound and diagnostic hint only** (updated in place when pushes coalesce). The actual target is the remote head read after the successful claim (§2.8.1, D39) |
| attempts | int NOT NULL DEFAULT 0 | Default required: column-list inserts (e.g. by `eeip_lifecycle`) rely on it (D38 C5) |
| max_attempts | int NOT NULL | Supplied on insert |
| next_attempt_at | timestamptz NULL | IDX (status, next_attempt_at) |
| enqueued_at | timestamptz NULL | Last Celery send; used by the reconciler to re-enqueue lost messages |
| lease_generation | bigint NOT NULL DEFAULT 0 | Incremented on every claim and on every reclaim (D14 fencing) |
| lease_owner | text NULL | Worker identity holding the current lease |
| lease_expires_at | timestamptz NULL | Set and compared with `clock_timestamp()` (§2.8.1) |
| heartbeat_at | timestamptz NULL | Last successful heartbeat |
| error_code, error_detail | text NULL | error detail never contains tokens or file content; Auditor-facing views show only path-free error information (D34) |
| celery_task_id | text NULL | |
| started_at, finished_at | timestamptz | |
| | | Partial UQ (repository_id) WHERE job_type = 'sync' AND status IN ('queued','retry_wait'); partial UQ (repository_id) WHERE job_type = 'sync' AND status = 'running'; **v1.0 (D35-A1):** partial UQ (installation_id) WHERE job_type = 'discover' AND status IN ('queued','retry_wait') and partial UQ `ingestion_jobs_discover_running_uq` (installation_id) WHERE job_type = 'discover' AND status = 'running' (replacing v0.9's single active-discover index); the running-sync index is named `ingestion_jobs_sync_running_uq`; partial UQ (repository_id) WHERE job_type = 'delete_repository' AND status IN ('queued','retry_wait','running'); IDX (status, lease_expires_at) for the reconciler; partial IDX (organization_id, id) WHERE status IN ('running','queued','retry_wait') (R1 discovery, D40). Every column not supplied by a column-list insert is nullable or has a default (D38 C5) |

**Job scope (D35 — Approved, v0.7):**

| Job type | `repository_id` | `installation_id` | `snapshot_id` | `target_commit_sha` | `embedding_model_id` | Active-job uniqueness |
|---|---|---|---|---|---|---|
| `discover` | forbidden (NULL) | **required** | forbidden | forbidden | forbidden | One pending and one running per installation (D35-A1, v1.0; was "one active") |
| `sync` | **required** | forbidden (derived from the repository) | optional (set once building) | optional (coalescing target) | forbidden | One pending and one running per repository |
| `embed` | **required** | forbidden | optional (one snapshot's chunks, or NULL for repository-wide reconciliation or model backfill) | forbidden | **required** | None (deduplicated by `idempotency_key`) |
| `delete_repository` | **required** | forbidden | forbidden | forbidden | forbidden | One active per repository |

```sql
CONSTRAINT job_type_valid CHECK (job_type IN ('discover','sync','embed','delete_repository')),
CONSTRAINT job_scope CHECK (
     (job_type = 'discover'
        AND installation_id IS NOT NULL AND repository_id IS NULL
        AND snapshot_id IS NULL AND target_commit_sha IS NULL AND embedding_model_id IS NULL)
  OR (job_type = 'sync'
        AND repository_id IS NOT NULL AND installation_id IS NULL AND embedding_model_id IS NULL)
  OR (job_type = 'embed'
        AND repository_id IS NOT NULL AND installation_id IS NULL
        AND embedding_model_id IS NOT NULL AND target_commit_sha IS NULL)
  OR (job_type = 'delete_repository'
        AND repository_id IS NOT NULL AND installation_id IS NULL
        AND snapshot_id IS NULL AND target_commit_sha IS NULL AND embedding_model_id IS NULL)
)
```

- **Nullable-column guarantees (R4):** the snapshot FK `(organization_id, repository_id, snapshot_id)` is fully checked whenever `snapshot_id` is set, because `job_scope` guarantees `repository_id IS NOT NULL` for every job type that may carry a snapshot (`sync`, `embed`) and forbids `snapshot_id` for `discover` and `delete_repository`. The installation and repository FKs pair a nullable column with `organization_id NOT NULL`, so they are fully checked whenever set.
- **Indexes:** the sync indexes are filtered on `job_type = 'sync'`, whose rows always have `repository_id`; the discovery indexes key on `installation_id` (always set for `discover`); the deletion index keys on `repository_id` (always set for `delete_repository`). No index depends on NULL semantics.
- **RLS:** organization policy unchanged. Under the API role's repository-scoped policy, `repository_id = ANY(…)` evaluates to NULL for `discover` rows, so **discovery jobs are invisible to the API role by design**; discovery progress is shown through `connector_sync_runs` (organization-level RLS). Workers (`eeip_worker`) see all jobs of their organization.
- `delete_repository` jobs reference a repository row that is soft-deleted (status `deleted`, `deleted_at`), not removed, so the job row survives deletion; only an organization purge removes both.
- **D35-A1 (v1.0):** a discover job has no payload or mode; its scope is exactly `(organization_id, installation_id)`, so concurrent requests can never overwrite one another — an insert either creates the pending job or does nothing.

**`repository_access_holds`** (tenant table — v1.0, A4/W-14r2; insert-only ledger of access-hold sources, §2.8.6)

| Column | Type | Notes |
|---|---|---|
| organization_id | uuid NOT NULL | |
| repository_id | uuid NOT NULL | FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE |
| source_key | text NOT NULL | `delivery:<delivery_id>` or `discover:<job_id>` |
| hold_generation | bigint NOT NULL | The generation assigned to this source in the placing statement; never updated |
| placed_at | timestamptz NOT NULL | |
| | | PK (organization_id, repository_id, source_key); UQ (organization_id, repository_id, hold_generation) |

- RLS enabled and forced with `org_isolation`; no `repo_scope_api` policy is needed because `eeip_api` has no privilege on the table.
- Privileges: `eeip_worker` INSERT and SELECT only (no UPDATE, no DELETE); `eeip_maintenance` SELECT on the listed columns and DELETE for retention.
- **Retention:** a row is deleted only when (1) its generation is resolved (`hold_generation <= repositories.hold_resolved_generation`), (2) `placed_at` is older than `:ledger_retention`, which is longer than failed-delivery retention plus the replay window, and (3) for a `delivery:` source, no `webhook_deliveries` row with that ID is non-terminal or still replayable. Unresolved rows are never deleted. Deleting a resolved row cannot change hold state, which lives in the repository counters; audit events remain the long-term history.

**`operator_audit_events`** (global table — v1.0, A2/W-12r; append-only platform audit of operator replay, §4.1.2)

| Column | Type | Notes |
|---|---|---|
| id | uuid | PK |
| delivery_id | text NOT NULL | The replayed delivery |
| operator_login | text NOT NULL DEFAULT `session_user` | Database-authenticated per-person login; a trigger enforces `= session_user`, so the caller cannot supply it |
| reason, ticket_ref | text NOT NULL | Mandatory; not identity fields |
| xact_id | xid8 NOT NULL DEFAULT `pg_current_xact_id()` | Lets the delivery transition trigger require an audit row in the same transaction |
| created_at | timestamptz NOT NULL DEFAULT `clock_timestamp()` | |

Contains no tenant data and no payload. Retention is longer than delivery retention.

#### 3.3.5 Assistant, feedback, audit and usage

| Table | Key columns | Constraints and indexes |
|---|---|---|
| `conversations` | id PK, organization_id, user_id, project_id NULL, repository_scope uuid[], title | FK (organization_id, user_id) → organization_members(organization_id, user_id) ON DELETE CASCADE [Decision Q4: retention on member removal]; FK (organization_id, project_id) → projects; `repository_scope` cannot be FK-enforced — validated on write and always intersected with authorized repos on use; IDX (organization_id, user_id, created_at DESC) |
| `messages` | id PK, organization_id, conversation_id, role, content, question_class, status (`answered`, `insufficient_evidence`, `refused`, `degraded`, `error`), cited_repository_ids uuid[], retrieval_trace jsonb (IDs and scores only), usage_event_id NULL | FK (organization_id, conversation_id) → conversations(organization_id, id) ON DELETE CASCADE; IDX (conversation_id, created_at) |
| `answer_citations` | id PK, organization_id, message_id, ordinal, repository_id, commit_sha, file_version_id (no FK — survives GC), blob_sha, path, start_line, end_line, validation_status | FK (organization_id, message_id) → messages(organization_id, id) ON DELETE CASCADE; FK (organization_id, repository_id) → repositories(organization_id, id) ON DELETE CASCADE; IDX (message_id) |
| `repository_summaries` | id PK, organization_id, repository_id, snapshot_id, content jsonb, model, usage_event_id | FK (organization_id, repository_id, snapshot_id) → index_snapshots(organization_id, repository_id, id) ON DELETE CASCADE; UQ (repository_id, snapshot_id) |
| `impact_reports` | id PK, organization_id, user_id, repository_id, snapshot_id, input jsonb, result jsonb, usage_event_id NULL | FK (organization_id, repository_id) → repositories ON DELETE CASCADE; IDX (organization_id, created_at DESC) |
| `user_feedback` | id PK, organization_id, user_id, target_type (`message`, `search`, `impact`), target_id, rating (−1, 1), reason_codes text[], comment | IDX (organization_id, target_type, target_id); target ownership checked in app |
| `audit_events` | id PK, organization_id NULL, actor_type (`user`, `system`, `github`), actor_user_id NULL, action, target_type, target_id, outcome, ip, user_agent, correlation_id, metadata jsonb, created_at | IDX (organization_id, created_at DESC); IDX (organization_id, action, created_at DESC); **INSERT/SELECT only** for app roles; NULL-org (platform) events invisible to tenant contexts |
| `model_usage_events` | id PK, organization_id, user_id NULL, feature, provider, model, **provider_call_id** (stable idempotency identifier, generated before the call), provider_request_id NULL, job_id NULL (plain reference, no FK — usage records must survive job and repository deletion), input_tokens, output_tokens, cached_tokens, latency_ms, status (`started`, `completed`, `failed`, `unknown_outcome`), is_estimated boolean, estimated_cost NULL, price_table_ref NULL | **UQ (provider_call_id)**; IDX (organization_id, created_at); IDX (status, created_at) for the usage reconciler. Written in its own unfenced transactions before and after every billable call (§2.8.2, B4). **No project attribution in MVP** — hence the Eng Lead usage view is limited to their own usage (U2, D33); project attribution may be revisited at M7. |
| `provider_price_tables` (global) | id PK, provider, model, unit prices, currency, source_url, checked_at | Estimated cost display only; never hardcoded |

### 3.4 Credentials

- The GitHub **App private key** (long-lived signing key) is stored in a secrets manager in production and a Docker secret file in development, mounted read-only **only** into the API and `sync` workers, **not** placed in environment variables, and never passed to git subprocesses. The webhook secret is a platform secret (secrets manager in production; Docker secrets / env in development — §5.4.4).
- The **App JWT** is generated from the private key, short-lived and memory-only.
- Installation tokens are minted **per job**, held **only in process memory**, and never written to Postgres, Redis, disk, logs or task arguments. **Sync tokens** are scoped to one repository with read-only permissions (D25 core, part of D2's conditions); **discovery tokens** are installation-wide and metadata-read only (D25 refinements). Full credential model: §5.4.0. v0.1's encrypted Redis token cache is removed: minting per job is simpler and removes a storage location for secrets.
- MVP has **no tenant credential table**. [Future] Token-based connectors (Jira etc.) will use an envelope-encrypted `connector_credentials` table.

### 3.5 ER diagram

```mermaid
erDiagram
  users ||--o{ user_sessions : has
  users ||--o{ organization_members : joins
  organizations ||--o{ organization_members : has
  organizations ||--o{ invitations : issues
  organizations ||--|| org_ai_settings : configures
  organizations ||--o{ projects : owns
  projects ||--o{ project_members : has
  organization_members ||--o{ project_members : "must be"
  projects ||--o{ project_repositories : groups
  organizations ||--o{ repository_installations : connects
  repository_installations ||--o{ repositories : grants
  repositories ||--o{ project_repositories : "assigned (admin only)"
  repositories ||--o{ index_snapshots : builds
  index_snapshots ||--o| repositories : "active snapshot"
  repositories ||--o{ branches : has
  repositories ||--o{ commits : has
  commits ||--o{ commit_files : touches
  repositories ||--o{ file_versions : contains
  index_snapshots ||--o{ file_versions : "first seen in"
  file_versions ||--o{ symbols : defines
  file_versions ||--o{ code_chunks : split_into
  file_versions ||--o{ file_imports : declares
  symbols ||--o{ code_chunks : anchors
  code_chunks ||--o{ chunk_embeddings : embedded_as
  embedding_models ||--o{ chunk_embeddings : produces
  file_versions ||--o{ secret_findings : flags
  file_versions ||--o{ codeowners_rules : declares
  repositories ||--o{ graph_nodes : scopes
  graph_nodes ||--o{ graph_edges : source
  graph_nodes ||--o{ graph_edges : target
  file_versions ||--o{ graph_edges : "evidence for"
  organizations ||--o{ services : defines
  services ||--o{ service_mappings : maps
  repositories ||--o{ service_mappings : mapped_by
  repository_installations ||--o{ connector_sync_runs : logs
  repositories ||--o{ ingestion_jobs : runs
  organization_members ||--o{ conversations : starts
  conversations ||--o{ messages : contains
  messages ||--o{ answer_citations : cites
  repositories ||--o{ answer_citations : "cited in"
  index_snapshots ||--o{ repository_summaries : summarized
  repositories ||--o{ impact_reports : analysed
  users ||--o{ user_feedback : gives
  organizations ||--o{ audit_events : records
  organizations ||--o{ model_usage_events : meters
```

### 3.6 Key query patterns and supporting indexes

| Query | Pattern | Index |
|---|---|---|
| Authorized repository IDs | role check; `project_members ⋈ project_repositories` | UQ (organization_id, user_id); IDX project_members (organization_id, user_id); PK project_repositories |
| Lexical search | `search_doc @@ query` AND `repository_id = ANY(:ids)` AND file version active | GIN (search_doc); IDX (repository_id); partial UQ on active file versions |
| Symbol/path search | `qualified_name % :q`, `path ILIKE` | trigram on symbols.qualified_name, file_versions.path |
| Vector kNN | `ORDER BY embedding <=> :q` with repository filter | HNSW; IDX (repository_id) |
| Reverse dependencies | recursive CTE on `dst_node_id`, active edges, authorized repositories | IDX (dst_node_id, edge_type) |
| File history / owners | `commit_files` by (repository_id, path) | IDX (repository_id, path, commit_id) |
| Missing embeddings | active chunks without `chunk_embeddings` row for active model | IDX (repository_id) on both tables |
| Job polling | `status = 'queued' AND next_attempt_at <= now()` | IDX (status, next_attempt_at) |
| Audit listing | by org, time, action | IDX (organization_id, created_at DESC), (organization_id, action, created_at DESC) |
| Access review | members × projects × repositories | Existing FKs/PKs |

### 3.7 Capacity note

At ~500 engineers and ~1,000 repositories expect **millions of chunks**. A 1,024-dimension float32 vector is about 4 KB, so 5M chunks ≈ 20 GB plus the HNSW index, which performs best in RAM. Mitigations: choose dimension from the benchmark; evaluate half-precision vectors [Verify]; never embed excluded or generated files; partition `chunk_embeddings` by organization if needed. Qdrant remains the documented escape hatch (D7).

### 3.8 Tenant integrity review

This section is the result of reviewing every tenant-owned table for ways a row could reference another tenant's (or another repository's) data.

#### 3.8.1 Rules

| # | Rule | Enforced by |
|---|---|---|
| R1 | Every tenant-owned table has `organization_id NOT NULL` | Schema |
| R2 | Every tenant table that is the target of a foreign key has `UNIQUE (organization_id, id)`; repository-scoped targets also have `UNIQUE (organization_id, repository_id, id)` | Schema |
| R3 | Every FK between tenant tables includes `organization_id`; every FK between repository-scoped tables also includes `repository_id` | Schema — a row physically cannot point at a row with a different organization or repository |
| R4 | Nullable foreign-key columns use composite foreign keys whose other columns are `NOT NULL`, **or are guaranteed non-null by a CHECK constraint whenever the referencing column is set**, so that `MATCH SIMPLE` fully checks every reference that exists (e.g. `ingestion_jobs` snapshot FK guaranteed by `job_scope`, §3.3.4) | Schema + schema guard (§3.8.7) |
| R5 | No polymorphic references that the database cannot check (v0.1 `graph_nodes.ref_id` removed). Unavoidable unchecked references (`conversations.repository_scope`, `user_feedback.target_id`, `answer_citations.file_version_id`) are validated on write **and** re-authorized on every read | Schema + application |
| R6 | RLS enabled and forced; every policy has `USING` and `WITH CHECK`; context read with `current_setting(…, true)` so missing context returns no rows | Schema |
| R7 | Repository-scoped content tables carry a second RLS condition on `repository_id` for the API role (§3.8.3) | Schema |
| R8 | Application never sets session-level settings; only `SET LOCAL` inside a transaction (safe with connection pooling) | Code review + test |
| R9 | Global tables (`users`, `user_sessions`, `webhook_deliveries`, `embedding_models`, `provider_price_tables`, `installation_routes`, `operator_audit_events`) contain no tenant source content; their per-role privileges are fixed in §3.1 | Schema review + schema guard |
| R10 | Automated schema guard test enforces R1–R7 on every migration (§3.8.7) | CI |
| R11 | Graph edges may cross repositories only to organization-level `package` nodes; file-derived edges are bound to their source file version (§3.8.6) | Schema (composite FKs + CHECK) + application |

#### 3.8.2 Review of the high-risk tables

| Table | Risk if wrong | Integrity design |
|---|---|---|
| `file_versions` | File attributed to another tenant's or repository's repository | FK (organization_id, repository_id) → repositories(organization_id, id); UQ (organization_id, repository_id, id) as target for children |
| `symbols` | Symbol attached to a file in another repository; parent symbol in another file/repo | FK (organization_id, repository_id, file_version_id) → file_versions; FK (organization_id, repository_id, parent_symbol_id) → symbols |
| `code_chunks` | Chunk content served under the wrong repository's permissions — the most dangerous case, because authorization filters on `code_chunks.repository_id` | FK (organization_id, repository_id, file_version_id) → file_versions(organization_id, repository_id, id) guarantees `code_chunks.repository_id` equals the file version's repository; symbol FK likewise |
| `chunk_embeddings` | Vector search filters on its own `repository_id` copy; if it disagreed with the chunk, a vector hit could bypass the repository filter | FK (organization_id, repository_id, chunk_id) → code_chunks(organization_id, repository_id, id) guarantees the copy is identical to the chunk's; additionally, vector results are always joined back to `code_chunks` and `file_versions` and filtered there |
| `graph_edges` | Edge connecting nodes of different tenants or different repositories; edge evidence from an unauthorized repository revealed through traversal | Composite FKs carry each endpoint's org, scope and type; CHECK `edge_shape` permits cross-repository edges only to organization-level `package` nodes; source file version FK includes `repository_id`; traversal authorization (§3.8.6) |
| `graph_nodes` | Node of one tenant reused by another; organization-level node revealing unauthorized dependents | UQ includes organization_id and scope; only `package`/`service` may be organization-level (CHECK); organization-level nodes reachable only through authorized edges (§3.8.6) |
| `repositories` ↔ `index_snapshots` | Active snapshot pointing at another repository's snapshot, or SHA disagreeing with snapshot | FK (organization_id, id, active_snapshot_id, indexed_commit_sha) → index_snapshots(organization_id, repository_id, id, commit_sha) |
| `project_repositories` | Project in tenant A granted a repository of tenant B | Both FKs composite on organization_id |
| `project_members` | Non-member of the org granted project access; access kept after removal from org | FK (organization_id, user_id) → organization_members(organization_id, user_id) ON DELETE CASCADE |
| `answer_citations` / `messages` | Code-derived answer text remains readable after the user loses access | `cited_repository_ids` on messages; read-time rule in §5.3.5 |

#### 3.8.3 RLS policies

Organization-level policy (all tenant tables):

```sql
ALTER TABLE <t> ENABLE ROW LEVEL SECURITY;
ALTER TABLE <t> FORCE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON <t>
  USING      (organization_id = current_setting('app.org_id', true)::uuid)
  WITH CHECK (organization_id = current_setting('app.org_id', true)::uuid);
```

Repository-scoped policy (**Approved — conditional on M5/M6 performance validation — D21**) on content tables for the API role: `file_versions`, `symbols`, `code_chunks`, `chunk_embeddings`, `file_imports`, `graph_edges`, `commits`, `commit_files`, `codeowners_rules`, `secret_findings`, `index_snapshots`, `repository_summaries`, `ingestion_jobs`, `service_mappings`; and on `graph_nodes` with an explicit exception for organization-scoped nodes:

```sql
CREATE POLICY repo_scope_api ON code_chunks
  AS RESTRICTIVE
  FOR ALL TO eeip_api
  USING (repository_id = ANY (
           string_to_array(current_setting('app.repo_ids', true), ',')::uuid[]));

CREATE POLICY repo_scope_api ON graph_nodes
  AS RESTRICTIVE
  FOR ALL TO eeip_api
  USING (   scope_type = 'organization'
         OR repository_id = ANY (
              string_to_array(current_setting('app.repo_ids', true), ',')::uuid[]));
```

Organization-scoped nodes (`package`, `service`) pass this policy, so they are protected by the traversal and mapping authorization rules in §3.8.6 rather than by repository scope: they are returned only when reached through authorized edges or mappings.

- Restrictive policies are AND-ed with the organization policy.
- The `eeip_worker` role has no repository restriction (indexing needs all repositories of the job's organization), but is still bound by the organization policy. `eeip_api` is not granted membership in `eeip_worker` and cannot `SET ROLE` to it.
- `repositories` itself keeps organization-level RLS only (the authorization query must read it); catalog listing is filtered in the application, and repository metadata contains no source content. The only additional policies on `repositories` are the `lifecycle_*` policies, which apply solely to `eeip_lifecycle` (§3.8.3.1).
- **Validation needed (M5/M6):** query plans with RLS predicates on GIN and HNSW indexes, and the cost of large `repo_ids` arrays for admins. **Fallback** if performance is unacceptable: keep organization-level RLS plus the mandatory application predicate, and record the decision in an ADR.

**Role boundaries for system-initiated writes (v0.7, D37):**

- The repository-scoped policy has no separate `WITH CHECK`, so PostgreSQL applies its `USING` expression to inserts and updates as well [Verify]. The API therefore cannot write repository-scoped rows (such as `ingestion_jobs`) for repositories outside `app.repo_ids`, and it has no user from which to derive `app.repo_ids` when handling a webhook.
- Consequently **webhook events are processed by the `process_webhook` worker task** (`eeip_worker`, organization scope), not by the API. The worker resolves the organization through the global `installation_routes` table (SELECT only), then sets `app.org_id` before touching any tenant table.
- Admin-initiated actions stay in the API. **Disconnect, revocation and deselection** use the separate management-purpose authorization of §3.8.3.1 (D38), because `authorized_repository_ids()` (§5.3.1) excludes repositories in `discovered`, `selected` or `error` status, or without a published snapshot. Without D38, `repo_scope_api` would make the revocation transaction's job `UPDATE` match zero rows **silently** (active jobs not fenced) and its deletion-job `INSERT` fail. **Admin selection and manual reindex** (D39) do not need any job write in the API: the API only updates the repository row (`sync_request_generation`, organization-level RLS), and a worker materializes the sync job under organization scope (§2.8.2). **The API never creates sync jobs**, and `eeip_lifecycle` remains limited to revocation/deselection.
- Cross-tenant reconciler discovery runs as `eeip_maintenance` (assumed by `eeip_scheduler`) with column-limited grants and predicate-bounded permissive SELECT policies; all resulting tenant changes run as `eeip_worker` under organization RLS (D40, §2.8.4).
- `discover` job rows (`repository_id` NULL) are invisible to the API role (§3.3.4); this is intended.

#### 3.8.3.1 Management-purpose authorization for admin lifecycle operations (D38 — Approved, v0.8)

**Goal:** immediate, synchronous admin disconnect/revocation/deselection for repositories in every lifecycle state (`discovered`, `selected`, `indexing`, `ready`, `error`) **without** widening `authorized_repository_ids()`, `app.repo_ids` or any content access.

**Mechanism (four layers, all required):**

1. **A dedicated database role `eeip_lifecycle`** (`NOLOGIN`, not a table owner, no `BYPASSRLS`, no membership in any other role). It holds **no privilege on any content table** (`file_versions`, `symbols`, `code_chunks`, `chunk_embeddings`, `file_imports`, `graph_nodes`, `graph_edges`, `commits`, `commit_files`, `codeowners_rules`, `secret_findings`, `index_snapshots`, `repository_summaries`, `service_mappings`, conversations, messages, citations, …). Without a grant, PostgreSQL refuses access regardless of RLS or session settings — this is a hard privilege boundary, not defence in depth.
2. **Column-limited grants** on exactly the two tables the revocation transaction must write:

   ```sql
   CREATE ROLE eeip_lifecycle NOLOGIN NOINHERIT NOBYPASSRLS;

   -- ingestion_jobs: only what the revocation transaction reads and writes
   GRANT SELECT (id, organization_id, repository_id, job_type, status, lease_generation)
     ON ingestion_jobs TO eeip_lifecycle;
   GRANT UPDATE (status, lease_generation, finished_at)
     ON ingestion_jobs TO eeip_lifecycle;
   GRANT INSERT (id, organization_id, repository_id, job_type, status, idempotency_key, max_attempts)
     ON ingestion_jobs TO eeip_lifecycle;          -- all other columns take their defaults

   -- repositories: lifecycle fields only
   GRANT SELECT (id, organization_id, status, deletion_pending)
     ON repositories TO eeip_lifecycle;
   GRANT UPDATE (status, deletion_pending, updated_at)
     ON repositories TO eeip_lifecycle;

   -- no DELETE anywhere; no other table; no audit_events grant (audit is written as eeip_api, below)

   -- eeip_api may switch to the role but does not inherit its privileges (PostgreSQL ≥ 16)
   GRANT eeip_lifecycle TO eeip_api WITH INHERIT FALSE, SET TRUE;
   ```

   `error_detail`, lease owner and expiry, heartbeat, attempts, targets, snapshots and model IDs are not readable or writable by `eeip_lifecycle`. **PostgreSQL ≥ 16 is required** (the `WITH INHERIT` / `WITH SET` grant options were introduced in 16); no fallback for older versions is supported (D38 C1). The selected major version is **PostgreSQL 18** (P-4, 8 Dec 2026; §9).
3. **Command-specific restrictive RLS policies `TO eeip_lifecycle`**, keyed on a **separate** transaction-local setting `app.repo_management_ids`. Each expression begins with `current_user <> 'eeip_lifecycle' OR …` (D38 C2), so the policy is a no-op for any other role even if PostgreSQL were to apply it to a non-inheriting member — the official documentation states only that "normal role membership and inheritance rules apply" and does not settle the `INHERIT FALSE` case, which is therefore also covered by a runtime test:

   ```sql
   -- ingestion_jobs ------------------------------------------------------------
   CREATE POLICY lifecycle_jobs_select ON ingestion_jobs
     AS RESTRICTIVE FOR SELECT TO eeip_lifecycle
     USING (current_user <> 'eeip_lifecycle'
            OR (repository_id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[])
                AND job_type IN ('sync','embed','delete_repository')));

   CREATE POLICY lifecycle_jobs_cancel ON ingestion_jobs
     AS RESTRICTIVE FOR UPDATE TO eeip_lifecycle
     USING      (current_user <> 'eeip_lifecycle'
                 OR (repository_id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[])
                     AND job_type IN ('sync','embed')
                     AND status IN ('queued','retry_wait','running')))
     WITH CHECK (current_user <> 'eeip_lifecycle'
                 OR (repository_id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[])
                     AND job_type IN ('sync','embed')
                     AND status = 'cancelled'));

   CREATE POLICY lifecycle_jobs_insert_delete ON ingestion_jobs
     AS RESTRICTIVE FOR INSERT TO eeip_lifecycle
     WITH CHECK (current_user <> 'eeip_lifecycle'
                 OR (repository_id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[])
                     AND job_type = 'delete_repository'
                     AND status = 'queued'));

   -- repositories --------------------------------------------------------------
   CREATE POLICY lifecycle_repos_select ON repositories
     AS RESTRICTIVE FOR SELECT TO eeip_lifecycle
     USING (current_user <> 'eeip_lifecycle'
            OR id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[]));

   CREATE POLICY lifecycle_repos_update ON repositories
     AS RESTRICTIVE FOR UPDATE TO eeip_lifecycle
     USING      (current_user <> 'eeip_lifecycle'
                 OR (id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[])
                     AND status <> 'deleted'))
     WITH CHECK (current_user <> 'eeip_lifecycle'
                 OR (id = ANY (string_to_array(current_setting('app.repo_management_ids', true), ',')::uuid[])
                     AND status IN ('revoked','discovered')
                     AND deletion_pending = true));
   ```

   There is deliberately **no** `FOR DELETE` policy and no `DELETE` grant, and no lifecycle policy on any other table.
4. **A narrow guard trigger** for the one value RLS cannot constrain (the relationship between old and new values). The trigger function is declared **`SECURITY INVOKER`** explicitly (D38 C4): a `SECURITY DEFINER` function would see its owner as `current_user` and the guard would never fire.

   ```sql
   -- BEFORE UPDATE ON ingestion_jobs FOR EACH ROW, function SECURITY INVOKER
   -- if current_user = 'eeip_lifecycle':
   --   require NEW.status = 'cancelled'
   --       AND OLD.status IN ('queued','retry_wait','running')
   --       AND OLD.job_type IN ('sync','embed')
   --       AND NEW.lease_generation = OLD.lease_generation + 1
   --       AND NEW.finished_at IS NOT NULL
   --   otherwise RAISE EXCEPTION
   ```

   It guarantees that the management scope can only perform the approved fencing increment, never set an arbitrary generation (for example to revive a fenced worker). It is a plain invoker trigger, not a `SECURITY DEFINER` bypass.

**Silent-filter safeguards (D38 C4, C6).** Rows failing an `UPDATE`'s `USING` policy are silently skipped (official CREATE POLICY documentation), so the lifecycle helper:

- asserts `current_user = 'eeip_lifecycle'` immediately after `SET LOCAL ROLE` and before steps 1–3;
- asserts that the repository `UPDATE` affected exactly as many rows as there are management IDs, otherwise rolls the whole transaction back (no audit row is written for a change that did not happen); missed job cancellations are additionally blocked by B1, which requires `deletion_pending = false`;
- uses **no savepoints** inside the role-switched block (rolling back to an earlier savepoint would silently revert `SET LOCAL ROLE`);
- uses **no `RETURNING`** in lifecycle statements, or only on granted columns (`RETURNING` requires SELECT on the returned columns).

**Documentation verification status (D38).** Verified against the official PostgreSQL documentation (current docs at the time of review: PostgreSQL 19; the grant options date from 16): `WITH INHERIT` / `WITH SET` grant options and defaults; `SET ROLE` checks the **session** user's SET option and `SET LOCAL` ends with the transaction (and is undone by rolling back to an earlier savepoint); `RESET ROLE` returns to the connection-time setting or the session user; permissive policies are combined with OR, restrictive with AND, and at least one permissive policy must pass; `PUBLIC` policies apply to all roles; SELECT policies also apply to `UPDATE … WHERE` (existing row, and new row when read access is required); `UPDATE` needs SELECT on columns read in expressions or conditions; `INSERT` with a column list needs INSERT on those columns only; `ON CONFLICT DO NOTHING` without a conflict target needs no SELECT privilege, and INSERT `WITH CHECK` applies to every proposed row; referential-integrity checks bypass row security; functions default to `SECURITY INVOKER`. **Not settled by the documentation — runtime tests required before M3 (§9, D38 C7):** whether policies `TO eeip_lifecycle` apply to a non-inheriting member (mitigated by C2), `repo_scope_api` not applying after `SET LOCAL ROLE eeip_lifecycle`, partial unique indexes acting as arbiters for `ON CONFLICT DO NOTHING` without a target, and `current_user` inside the trigger after `SET LOCAL ROLE`.

**How PostgreSQL combines the policies.** For a given command, a row is accessible only if **at least one applicable permissive policy** passes **and every applicable restrictive policy** passes. A policy is applicable if its command matches (`FOR ALL` or the specific command) and the current role has the privileges of a role it targets.

- After `SET LOCAL ROLE eeip_lifecycle`, the current role is `eeip_lifecycle`. The permissive `org_isolation` policy (defined for all roles) still applies, so organization isolation and its `WITH CHECK` are unchanged. The restrictive `repo_scope_api` policy targets `eeip_api` and does **not** apply, because `eeip_lifecycle` is not a member of `eeip_api`. The `lifecycle_*` policies apply instead. So the old content scope cannot block the management operation, and the management scope is bounded by its own narrower policies.
- `UPDATE … WHERE …` and `SELECT … FOR UPDATE` read existing rows, so the `FOR SELECT` restrictive policy applies to them in addition to the `FOR UPDATE` policy. New rows of `UPDATE` must pass the `FOR UPDATE` `WITH CHECK`; new rows of `INSERT` must pass the `FOR INSERT` `WITH CHECK`. `INSERT … ON CONFLICT DO NOTHING` needs only the `INSERT` privilege and policy [Verify].
- Back as `eeip_api`, none of the `lifecycle_*` policies apply, because `eeip_api` does not inherit `eeip_lifecycle`'s privileges [Verify that policy applicability follows privilege inheritance — critical; covered by a test below]. Normal content access is therefore still governed exclusively by `repo_scope_api` and `app.repo_ids`.

**Deriving the management scope.** Only the authz function `management_repository_ids(user, org, target)` may produce the value, and only the context function `apply_management_context` may set `app.repo_management_ids` (`set_config(…, true)`, transaction-local; lint-enforced like the other `app.*` settings). It:

1. requires a verified, active membership of `user` in `org` with role **Owner or Admin** (otherwise 403/404 and no context is set);
2. resolves the target — a single repository from the path (`PATCH /repositories/{id}`) or all repositories of one installation (`DELETE /connectors/{id}`) — by querying `repositories` as `eeip_api` under organization RLS; IDs not belonging to `org` simply do not resolve, and repositories in status `deleted` are excluded;
3. returns only those resolved IDs. A request-supplied ID is never used without this resolution.

**Revocation transaction in the API with the management scope:**

```sql
BEGIN;                                               -- as eeip_api
-- apply_request_context (eeip.db), unchanged: set_config('app.org_id', …, true),
--   set_config('app.user_id', …, true), set_config('app.repo_ids', …, true)
SET LOCAL lock_timeout = :revoke_lock_timeout;
-- apply_management_context (eeip.db), only after the Owner/Admin check:
--   set_config('app.repo_management_ids', :mgmt_ids_csv, true)
SET LOCAL ROLE eeip_lifecycle;
  -- assert current_user = 'eeip_lifecycle' (C4); no savepoints, no RETURNING in this block
  -- 1. job rows first (B3): cancel and fence active work
  UPDATE ingestion_jobs
  SET    status = 'cancelled', lease_generation = lease_generation + 1, finished_at = clock_timestamp()
  WHERE  repository_id = ANY(:mgmt_ids) AND job_type IN ('sync','embed')
    AND  status IN ('queued','retry_wait','running');
  -- 2. repository rows — affected row count must equal the number of management IDs, else ROLLBACK (C4)
  UPDATE repositories
  SET    status = :new_status, deletion_pending = true, updated_at = clock_timestamp()
  WHERE  id = ANY(:mgmt_ids);
  -- 3. deletion jobs (idempotency_key per revocation event, C3)
  INSERT INTO ingestion_jobs (id, organization_id, repository_id, job_type, status, idempotency_key, max_attempts)
  VALUES … ON CONFLICT DO NOTHING;
RESET ROLE;                                          -- back to eeip_api, same transaction
  -- 4. audit event(s) in the same transaction (D31)
  INSERT INTO audit_events (…);
  -- connector disconnect only: UPDATE repository_installations SET status = 'removed' (organization RLS)
COMMIT;                                              -- role and both settings end with the transaction
-- 5. enqueue the delete_repository job(s) after commit (§2.8.1 step 1)
```

The steps, their order, the B3 lock order, the bounded `lock_timeout` and the D31 audit atomicity are exactly those of §2.8.2. Worker fencing (D14) is unchanged: step 1 waits for in-flight fenced writes (`FOR SHARE`) and then fences them.

**What the management scope cannot do:** read or write any content table (no grants); read job details beyond the granted columns; read or modify jobs of other repositories, other job types, or `discover` jobs; set any status other than `cancelled` on `sync`/`embed` jobs; change a lease generation other than by exactly +1 on cancellation; touch lease owner, expiry, heartbeat, attempts or targets; insert any job type other than `delete_repository` in `queued`; delete anything; act outside the organization in `app.org_id`.

**Relation to D21 and L1.** `eeip_lifecycle`'s lack of content grants is a hard boundary. The `app.repo_management_ids` restriction, like `app.repo_ids`, is defence in depth against application mistakes, not a boundary against a compromised API process (§3.8.4): code running as `eeip_api` can set the context or switch roles. That does not widen L1, because `eeip_api` can already update `repositories` under organization RLS and the management role confers strictly less data access than `eeip_api`.

#### 3.8.4 What RLS does and does not protect against

`app.org_id` and `app.repo_ids` are **ordinary session settings supplied by the application**. PostgreSQL cannot tell whether the values are correct; it only applies them. Any code running as `eeip_api` can set them to any value. Therefore:

| Scenario | Protected by RLS? | Notes |
|---|---|---|
| A query that **forgets** the repository or organization predicate (new endpoint, ORM relationship load, direct lookup by ID, raw SQL in a helper) | **Yes** | The main purpose of the layer. Rows outside the context set by the request's authorization step are not returned. |
| Context **missing** because a code path skipped the authorization step | **Yes (fails closed)** | Unset settings evaluate to `NULL`, so no rows match (see tests below) |
| Context **left over** from a previous request on a pooled connection | **Yes** | Context is only ever set with `SET LOCAL` / `set_config(…, true)`, which ends with the transaction |
| Writes that put a row in another organization | **Yes** | `WITH CHECK` on the organization policy |
| A bug that computes the **wrong** repository list (e.g. an incorrect `authorized_repository_ids` implementation) and passes it to both the SQL predicate and the setting | **No** | Both layers consume the same value. Covered by the authorization tests in §5.3.4, not by RLS. |
| **Compromised API process**, remote code execution, or an attacker able to run arbitrary SQL as `eeip_api` | **No** | The attacker can set `app.org_id`/`app.repo_ids` themselves. RLS is **not** a security boundary against this; neither the organization nor the repository policy is. |
| Management scope (D38) misused by an application bug (wrong `app.repo_management_ids`, or role switch outside the lifecycle transaction) | **Partly** | `eeip_lifecycle` has **no grants on content tables**, so no source or source-derived data can be read or written through it (privilege boundary). Its lifecycle writes are bounded by command-specific policies, column grants and the guard trigger; the repository list itself is defence in depth (same limitation as `app.repo_ids`), covered by the management tests in §5.3.4 |
| Maintenance discovery scope (D40) | **Partly** | `eeip_maintenance` can read only identifier and predicate columns of its registered sources (three in v0.9; v1.0 adds the R8, installation-cleanup and retention columns listed in §2.8.4) and its own bookkeeping tables (privilege boundary); it performs no tenant business writes for reconcilers. Frozen candidate lists are discovery snapshots, not authorization: every change is re-validated by an `eeip_worker` task under organization RLS |
| Forged or replayed Celery messages (G1) | **Yes, for data access** | Messages carry only identifiers; the worker sets `app.org_id` from the message and acts through conditional statements under organization RLS, so a forged pair matches zero rows. A broker compromise can cause denial of service or redundant idempotent work, not cross-tenant access (§2.8.5) |
| SQL injection | **Not by RLS** | Prevented by parameterized queries only (SQLAlchemy Core/ORM, no string-built SQL; lint rule). If injection allowed stacked statements, the attacker could change the settings. |

**Correct description of D21:** repository-scoped RLS is **defence in depth against accidental omission of authorization filters**. It is not an independent authorization mechanism, and this document makes no claim that it protects against malicious SQL or a compromised API process. **The application predicate (`repository_id = ANY(authorized_repository_ids)`) remains mandatory in every content query**; RLS does not replace it.

**Controls that limit a compromised API process** (they reduce impact; they do not prevent reading data the API role can reach): least-privilege `eeip_api` (not table owner, no DDL, no `BYPASSRLS`, insert-only audit log, no access to the GitHub App key's storage beyond its mounted secret, no access to worker-only secrets such as hosted embedding keys when not needed); network isolation of the database; parameterized queries; dependency and container scanning; audit and anomaly review of unusual query volumes.

**Remaining limitation (accepted for MVP):** a fully compromised API process can read any tenant data reachable by `eeip_api`. A database-enforced boundary against that threat would need, for example, per-request context signed by a separate trusted component and verified inside the database, per-tenant database roles, or a separate data-access service. These add significant complexity and are **not** planned for MVP; they are recorded as [Future] options to revisit with enterprise requirements.

#### 3.8.5 Context handling rules

- The **only** code that sets `app.org_id`, `app.user_id` and `app.repo_ids` is one function in `eeip.db` (`apply_request_context`), called by the API's authorization dependency with the output of `authorized_repository_ids()`. Values never come from request input.
- A lint rule forbids `SET`, `set_config` and `RESET` on `app.*` settings anywhere else, and forbids session-level (non-`LOCAL`) settings everywhere.
- **Management context (D38):** `app.repo_management_ids` is set **only** by `apply_management_context` with the output of `management_repository_ids()` (Owner/Admin membership verified, target resolved under organization RLS), and `SET LOCAL ROLE eeip_lifecycle` is issued **only** by the single lifecycle-transaction helper. A lint rule forbids both anywhere else. `app.repo_ids` is never derived from, or widened by, the management context, and content queries never read `app.repo_management_ids`.
- **Role switching and advisory locks (v0.9; extended v1.0):** lint forbids session-level `SET ROLE` everywhere (only `SET LOCAL ROLE` in the three approved helpers: lifecycle for `eeip_lifecycle`, scheduler for `eeip_maintenance`, and from v1.0 the operator-replay helper for `eeip_operator`), savepoints inside role-switched blocks and in job claim, reclaim and completion paths, and any direct `pg_advisory*` call or single-`bigint` advisory key (only the D40 registry helpers, including `eeip_route_lock`). Worker tasks set `app.org_id` only from the message's `organization_id` through `apply_worker_context`, then re-validate every action under organization RLS (G1).
- The context function rejects (raises) an empty organization ID and logs a security event if called twice in one transaction with different values.
- Request parameters such as `repository_ids` in search or conversation `repository_scope` are always **intersected** with the authorized set before use; they can narrow scope, never widen it. Pagination cursors are opaque and signed, and their contents are re-authorized on every page.

#### 3.8.6 Graph integrity and traversal authorization

**Intended rules:**

1. Cross-repository relationships exist **only** through supported organization-level nodes: `package` (via `DEPENDS_ON` edges) and `service` (via `service_mappings`).
2. File-derived relationships stay tied to their source file version and repository.
3. Traversal never reveals unauthorized repository nodes or metadata.

**Enforcement:**

| Rule | Database constraints | Application validation | Retrieval authorization |
|---|---|---|---|
| 1 · No direct repository-to-repository edges | Edge FKs carry each endpoint's real `scope_type`, `scope_key` and `node_type`; CHECK `edge_shape` requires `src_scope_type = 'repository' AND src_scope_key = repository_id`, and a destination with `dst_scope_type = 'repository' AND dst_scope_key = repository_id`, except the single shape `DEPENDS_ON → package` with `dst_scope_type = 'organization'`; CHECK `node_scope` allows only `package`/`service` at organization scope. An edge from a file in repository A to a file in repository B is rejected by the database, independently of UUID values. | Import resolvers resolve only within the source repository (MVP); unresolvable imports point to a repository-scoped `unresolved_module` node | — |
| 1 · Services | `service` nodes are organization-level but have **no edges in MVP**; repository ↔ service links live only in `service_mappings`, each row bound to one repository by composite FK | Admin/lead-only writes, audited | Services shown to a user only through mappings of authorized repositories; a service with no authorized mapping is invisible to non-admins |
| 2 · File-derived edges tied to their file version | CHECK `file_derived`: every edge except `git_history` has `source_file_version_id`; FK (organization_id, repository_id, source_file_version_id) guarantees the file version belongs to the edge's repository | The single graph writer (`graph` module) asserts that the source file node's path equals the source file version's path before insert; resolver unit tests | Only edges of active file versions are traversed |
| 3 · No disclosure through traversal | Repository-scoped RLS on `graph_edges` and `graph_nodes` (defence in depth, §3.8.4) | One traversal function used by the graph API and impact analysis; no other module queries graph tables | See below |

**Traversal authorization (all graph and impact queries):**

- The starting node must be in an authorized repository, otherwise 404.
- **Shared package visibility rule:** an organization-scoped `package` node is visible to a user **only if at least one active `DEPENDS_ON` edge from a repository the user is authorized for points to it**. This applies to every way of reaching it: as a traversal start (`node=` by ID or natural key), by direct lookup, in search or autocomplete, and in impact reports. If the rule is not met the API returns **404 with a body identical to a non-existent node**, so existence is not revealed. Because organization-scoped nodes pass the repository-scoped RLS policy by design (§3.8.3), this rule is enforced **only by the application** (the single traversal/lookup function) and is therefore covered by dedicated tests (§3.8.7).
- Each step of the recursive query requires `edge.repository_id = ANY(:authorized_repo_ids)` and an active edge; returned nodes must satisfy `(node.scope_type = 'repository' AND node.repository_id = ANY(:authorized_repo_ids)) OR (node.scope_type = 'organization' AND node.node_type = 'package')`, and organization-scoped nodes are included only when reached through such an edge.
- Organization-scoped `package` nodes are returned only when reached through an authorized edge. Reverse traversal from a package (`DEPENDS_ON` incoming) follows only edges whose `repository_id` is authorized, so dependents in unauthorized repositories are never returned.
- Aggregates ("used by N repositories"), `truncated` flags and result counts are computed over authorized rows only. The API never returns counts of filtered-out items.
- No endpoint lists organization-level nodes without going through authorized edges or mappings.

#### 3.8.7 Schema guard and integrity tests (CI, from M2)

**Schema guard** — an integration test introspects the catalog after migrations and fails if:

- a table with `organization_id` lacks forced RLS, or has a policy without `WITH CHECK`;
- a foreign key between two tenant tables does not include `organization_id`;
- a foreign key between two repository-scoped tables does not include `repository_id`;
- a repository-scoped content table lacks the `repo_scope_api` restrictive policy (once D21 is approved);
- `eeip_api` or `eeip_worker` owns a table, has `BYPASSRLS`, or `eeip_api` is a member of `eeip_worker`;
- **D38:** `eeip_lifecycle` owns a table, has `BYPASSRLS` or `LOGIN`, is a member of any role, holds any privilege on a content table, holds privileges on `ingestion_jobs`/`repositories` beyond the granted columns, holds `DELETE` anywhere, or lacks one of the `lifecycle_*` policies or the guard trigger; or `eeip_api`'s membership in `eeip_lifecycle` is inheriting; or a `lifecycle_*` policy expression lacks the `current_user <> 'eeip_lifecycle'` no-op clause (C2); or the guard trigger function is `SECURITY DEFINER` (C4); or an `ingestion_jobs` column outside the lifecycle INSERT list is `NOT NULL` without a default (C5);
- **D40:** members of `eeip_maintenance` other than exactly `eeip_scheduler`, or that membership inheriting, with ADMIN, or without SET; `eeip_maintenance` with `LOGIN`; `eeip_scheduler` with direct privileges, other memberships, `BYPASSRLS` or superuser; `eeip_api`, `eeip_worker` or `eeip_lifecycle` members of `eeip_maintenance` or `eeip_scheduler`; `eeip_maintenance` holding privileges on content tables or on non-granted columns of `ingestion_jobs`/`repositories`/`index_snapshots` (beyond the approved maintenance-task privileges); `reconciler_cursors`/`reconciler_cycle_items` accessible to any role other than `eeip_maintenance`; any role configured with a default `role` setting;
- a `SECURITY DEFINER` function exists that reads content tables;
- a composite foreign key has a nullable non-leading column that is neither `NOT NULL` nor guaranteed non-null by a CHECK whenever the referencing column is set (R4);
- `ingestion_jobs` lacks `job_type_valid`, `job_scope` or any of the **five** partial unique indexes (§3.3.4, D35-A1), or the running indexes are not named `ingestion_jobs_sync_running_uq` / `ingestion_jobs_discover_running_uq`;
- a global table's privileges differ from §3.1 (in particular: `installation_routes` writable by `eeip_api` other than INSERT, or by `eeip_worker` or `eeip_maintenance` at all; `embedding_models` or `provider_price_tables` writable by application roles; `webhook_deliveries` UPDATE by `eeip_worker` outside the W-7 columns);
- **PN-1 (v1.0):** any grant in `information_schema.role_table_grants` or `role_column_grants` for an application role that is not in the checked-in allow-list (§3.1.1), any missing allow-listed grant, any table-level UPDATE for an application role, or any `ALTER DEFAULT PRIVILEGES` entry (`pg_default_acl`) for an application role;
- **W-13r (v1.0):** the organization-bound FK `repository_installations` → `installation_routes` is missing, not `DEFERRABLE INITIALLY DEFERRED`, or not `NO ACTION`; or the route → installation FK is deferrable or not `ON DELETE CASCADE`;
- **W-12r (v1.0):** `eeip_operator` has `LOGIN`, `BYPASSRLS`, ownership or any tenant-table privilege; an `op_*` login has a direct grant, a membership other than `eeip_operator`, or an inheriting membership; any service login (`eeip_api`, `eeip_worker`, `eeip_scheduler`) is a member of `eeip_operator`; the delivery transition trigger or the `operator_login` trigger is missing, disabled or `SECURITY DEFINER`; any application role can set `session_replication_role`;
- **A4 (v1.0):** `repository_access_holds` grants `UPDATE` or `DELETE` to `eeip_worker`, or lacks its PK, UNIQUE generation key or forced RLS; `repositories` lacks CHECK `hold_order`.

**Policy guard (PN-3a — Approved, v1.0).** Introduced with the first policies in M2; it changes no existing policy and preserves D38 and D40 as approved:

| Assertion on `pg_policies` / `pg_auth_members` | Protects |
|---|---|
| The only **permissive** policy whose roles include `PUBLIC` is `org_isolation` | No permissive policy can OR around organization isolation for every role |
| Every other permissive policy has `roles = {eeip_maintenance}` and a name in the D40/G2 registry | D40's intentional, predicate-bounded maintenance discovery exception — unchanged |
| `eeip_api`, `eeip_worker`, `eeip_lifecycle` and `eeip_operator` are not members of `eeip_maintenance` | Maintenance policies cannot apply to them |
| Every `lifecycle_*` policy is `RESTRICTIVE`, has `roles = {eeip_lifecycle}`, and its `qual` / `with_check` begins with the `current_user <> 'eeip_lifecycle'` no-op clause; no other policy targets `eeip_lifecycle` | D38 layer 3 and C2 — unchanged |
| `eeip_lifecycle`'s column grants equal the approved list (§3.8.3.1) | D38 layer 2 — unchanged |

Effective policy per role (permissive policies OR-ed, then AND-ed with every applicable restrictive policy): `eeip_worker` → `org_isolation`; `eeip_api` → `org_isolation` AND `repo_scope_api` on content tables (`repositories` has organization RLS only); `eeip_lifecycle` → `org_isolation` AND `lifecycle_*`; `eeip_maintenance` → `org_isolation` OR the registered maintenance predicates, column-limited by grants. **Tests:** the guard passes on the approved policy set; it fails if a `lifecycle_*` policy becomes permissive, loses its no-op clause or gains another role, or if a permissive policy without `TO` is added; with `app.org_id` unset or set to another organization, `eeip_worker` placement, release and ledger inserts touch zero rows or are rejected by `WITH CHECK`.

**Integrity tests — `ingestion_jobs` scope (D35)** (each must fail with a constraint violation unless marked accepted):

| Case | Expected |
|---|---|
| `discover` with `installation_id`, no `repository_id` | Accepted |
| `discover` with `repository_id`, or without `installation_id`, or with `snapshot_id`/`target_commit_sha`/`embedding_model_id` | Rejected |
| `sync`/`embed`/`delete_repository` without `repository_id`, or with `installation_id` | Rejected |
| `embed` without `embedding_model_id`; non-`embed` with `embedding_model_id` | Rejected |
| `delete_repository` with `snapshot_id` or `target_commit_sha` | Rejected |
| `job_type` outside the four values | Rejected |
| `installation_id` of another organization; `snapshot_id` of another repository | Rejected (composite FKs) |
| Second **pending** `discover` or second **running** `discover` for the same installation; second active `delete_repository` for the same repository | Rejected (partial unique indexes) |
| One pending and one running `discover` for the same installation (D35-A1, v1.0) | Accepted |

**Integrity tests — tenant tables** (each must fail with a constraint violation):

- a chunk whose `repository_id` differs from its file version's repository;
- an embedding whose `repository_id` differs from its chunk's;
- any row for another organization under a given `app.org_id` (`WITH CHECK`).

**Integrity tests — graph nodes, both scope types:**

| Case | Expected |
|---|---|
| Repository-scoped `file` node with `repository_id` set and `scope_key = repository_id` | Accepted |
| Organization-scoped `package` node with `repository_id NULL` and `scope_key = organization_id` | Accepted |
| Organization-scoped `service` node with `service_id` set | Accepted |
| Node with `scope_type = 'organization'` and `node_type = 'file'` | Rejected |
| Node with `scope_type = 'repository'` and `node_type = 'package'` | Rejected |
| `scope_type = 'repository'` with `repository_id NULL`, or with `scope_key ≠ repository_id` | Rejected |
| `scope_type = 'organization'` with `repository_id` set, or with `scope_key ≠ organization_id` | Rejected |
| `scope_type` outside (`repository`, `organization`) | Rejected |
| `service` node without `service_id`, or non-service node with `service_id` | Rejected |

**Integrity tests — graph edges, both scope types:**

| Case | Expected |
|---|---|
| Same-repository shapes from §3.3.3 (CONTAINS, IMPORTS, CALLS heuristic, OWNED_BY, MODIFIED_IN) | Accepted |
| `DEPENDS_ON` from repository A's `repository` node to an organization-scoped `package` node | Accepted |
| `DEPENDS_ON` from repositories A and B to the same `package` node | Both accepted, each with its own `repository_id` |
| Edge from a node in repository A to a repository-scoped node in repository B | Rejected |
| `DEPENDS_ON` to an organization-scoped `service` node | Rejected |
| `DEPENDS_ON` from a `file` node, or `DEPENDS_ON` to a repository-scoped node | Rejected |
| `IMPORTS` (or any shape other than `DEPENDS_ON`) to an organization-scoped node | Rejected |
| Any edge whose source is organization-scoped | Rejected |
| Edge whose copied `src_/dst_scope_type`, `scope_key` or `node_type` disagrees with the referenced node | Rejected (FK) |
| **UUID-collision fixture:** a repository whose ID equals its organization's ID; `DEPENDS_ON` from another repository to a repository-scoped node in it | Rejected (scope type differs) |
| File-derived edge without `source_file_version_id`, or with a file version from another repository | Rejected |
| `git_history` edge with `source_file_version_id` set | Rejected |

**Integrity tests — node and edge identity immutability:**

| Case | Role | Expected |
|---|---|---|
| Node **without edges**: `UPDATE` of each identity column (`organization_id`, `repository_id`, `scope_type`, `scope_key`, `node_type`, `service_id`, `natural_key`, `id`) | `eeip_worker`, `eeip_api` | Permission denied (column privilege) |
| Node **without edges**: same updates | `eeip_maintenance`, table owner | Rejected by `graph_nodes_identity_immutable` trigger |
| Node **with edges** (as source and as destination): same updates | `eeip_worker`, `eeip_api` | Permission denied |
| Node **with edges**: same updates | `eeip_maintenance`, table owner | Rejected by trigger |
| Node **with edges**, test database with the trigger disabled | table owner | Rejected by FK (`ON UPDATE NO ACTION`) — proves the backstop |
| `UPDATE` of `display_label`, `metadata`, `updated_at` on nodes with and without edges | `eeip_worker` | Accepted |
| Identity change by delete + re-create inside a publish transaction | `eeip_worker` | Old node and its edges removed; new node and re-derived edges present after commit |
| Edge: `UPDATE` of each identity column (`id`, `organization_id`, `repository_id`, `src_node_id`, `src_scope_type`, `src_scope_key`, `src_node_type`, `dst_node_id`, `dst_scope_type`, `dst_scope_key`, `dst_node_type`, `source_file_version_id`, `edge_type`, `extraction_method`) | `eeip_worker`, `eeip_api` | Permission denied (column privilege) |
| Edge: same updates | `eeip_maintenance`, table owner | Rejected by `graph_edges_identity_immutable` trigger |
| Edge: `UPDATE` of `is_verified`, `confidence`, `evidence`, `commit_sha`, `last_verified_at` (within existing CHECK constraints) | `eeip_worker` | Accepted |
| Edge identity change by delete + insert inside a publish transaction | `eeip_worker` | Old edge removed; new edge with a new `id` present after commit |
| Schema guard: no FK to `graph_nodes` uses `ON UPDATE CASCADE`/`SET NULL`; both immutability triggers exist and are enabled; application roles hold no `UPDATE` privilege on the identity columns of `graph_nodes` or `graph_edges` | — | Pass |

**Disclosure tests — shared package nodes** (run with repository-scoped RLS active, since it does not restrict organization-scoped nodes; these tests validate the application rule):

| Case | Expected |
|---|---|
| Package P depended on **only** by unauthorized repository B; user requests `dependencies?node=<P id>` | 404, body identical to a non-existent node ID |
| Same, request by natural key (`node=package:pypi:x`) | 404, identical body |
| Same, P's name in search, autocomplete or any listing | P absent |
| Same, impact analysis on an authorized repository unrelated to P | P absent |
| P depended on by authorized A and unauthorized B | P visible; reverse traversal lists only A; "used by" count = 1; `truncated` unaffected by B |
| A's dependency on P removed in a newer snapshot (edge no longer active) | P becomes 404 for users authorized only for A |
| User's access to A removed | P becomes 404 for that user on the next request |
| Admin with access to B | P visible with both dependents |
| Status, headers and body for "exists but not visible" vs "does not exist" | Identical status and body; no distinguishing fields or headers. (Response-time differences are not asserted — timing tests are unreliable; this is an accepted minor side channel for MVP.) |

**Traversal tests:** reverse traversal from a package shared by an authorized and an unauthorized repository returns only the authorized dependent; counts and `truncated` exclude unauthorized rows; a service whose only mapping is in an unauthorized repository is invisible to non-admins; direct node IDs from an unauthorized repository return 404.

**RLS context tests** (run as `eeip_api`):

| Case | Expected |
|---|---|
| Missing context: no `app.org_id` / no `app.repo_ids` set | Zero rows from every tenant/content table; writes rejected |
| Empty repository list (`app.repo_ids = ''`) | Zero rows from content tables |
| Malformed values (non-UUID) | Query fails (error), never returns rows |
| Incorrect context: `app.repo_ids` lists a repository of **another organization** | Zero rows (organization policy) |
| Incorrect context: `app.org_id` of another organization with the correct user's repository list | Zero rows |
| Context leakage: set context in transaction 1, commit, run transaction 2 on the same pooled connection without context | Zero rows |
| Widening attempt via request: `repository_ids` in search / assistant includes unauthorized repositories | Results include authorized repositories only |
| Widening attempt via direct ID: file, chunk, node, snapshot, citation or job ID from an unauthorized repository | 404 |
| Widening attempt via tampered cursor | Rejected (signature) or re-authorized |
| Widening attempt via role: `SET ROLE eeip_worker` as `eeip_api` | Permission denied |
| Disabling RLS: `ALTER TABLE … DISABLE ROW LEVEL SECURITY` as `eeip_api` | Permission denied |

**Both layers tested separately:**

- **Application layer alone:** the full leakage suite runs against a test database where the repository-scoped policies are not installed. It must still show zero leaks, which proves every content query applies `authorized_repository_ids()`.
- **RLS layer alone:** a test hook removes the application repository predicate; the leakage suite must still show zero leaks for the accidental-omission case.
- **Static check:** content-table queries outside the approved modules, or query functions without an `authorized_repo_ids` parameter, fail lint.

---

## 4. AI architecture

### 4.1 End-to-end repository ingestion workflow

```mermaid
sequenceDiagram
  autonumber
  participant GH as GitHub
  participant API as FastAPI
  participant DB as PostgreSQL
  participant Q as Redis/Celery
  participant WS as sync worker
  participant WE as embed worker

  GH->>API: POST /webhooks/github (push)
  API->>API: verify X-Hub-Signature-256 on the raw body (constant-time); invalid → 401, nothing stored
  API->>DB: shared route lock; INSERT webhook_deliveries (delivery_id PK, minimal event_data, effect_class) ON CONFLICT DO NOTHING — duplicate → 202, stop
  API->>Q: enqueue process_webhook(delivery_id)
  API-->>GH: 202 Accepted
  Q->>WS: process_webhook (claim: claim_generation + 1, lease; §4.1.1)
  WS->>DB: fenced: delivery row FOR UPDATE; SELECT installation_routes → organization (unknown → status unrouted)
  WS->>DB: SET LOCAL app.org_id; UPSERT sync job, coalescing into the pending sync (skipped if deletion_pending); delivery → processed (same transaction)
  WS->>Q: enqueue sync (after commit)
  Q->>WS: run sync (atomic claim → lease_generation; heartbeats; §2.8.1)
  WS->>DB: fenced batches re-check job generation and repository status (§2.8.2)
  WS->>GH: mint sync token: one repo, read-only, memory only; refreshed in-job before expiry (§5.4.0)
  WS->>GH: git fetch via GIT_ASKPASS into noexec workspace
  WS->>WS: diff base..target; exclusions; language detection
  WS->>WS: secret detection + redaction (before anything is stored)
  WS->>WS: tree-sitter parse → symbols, imports; chunking
  WS->>DB: UPSERT index_snapshots, inactive file_versions, symbols, code_chunks, file_imports, commits
  WS->>DB: graph resolution → graph_nodes / graph_edges
  WS->>WS: git ls-tree verification
  WS->>DB: atomic publish (§3.2.3)
  WS->>GH: revoke token (best effort)
  WS->>WS: delete workspace (finally)
  WS->>Q: enqueue embed batches
  Q->>WE: embed batch
  WE->>DB: egress check per batch (only if hosted provider)
  WE->>DB: usage row 'started' with provider_call_id (own transaction, billable providers only)
  WE->>WE: EmbeddingProvider.embed (in-process model in dev)
  WE->>DB: usage row 'completed' (own transaction)
  WE->>DB: fenced batch: UPSERT chunk_embeddings; recompute embedding_status
```

#### 4.1.1 Webhook processing (D37 — Approved, v0.7; reliability amendment A1 and hint model A4 — Approved, v1.0)

The approved D37 security model is unchanged: HMAC over the raw body before anything is stored; minimal `event_data`; delivery-ID deduplication; the Celery message carries only `delivery_id`; processing in a worker task on the `sync` queue (D24); routing only through `installation_routes`; bounded retry of unknown installations, then `ignored` with an alert; admin disconnect immediate. v1.0 adds recovery, fencing and the hint model.

| Step | Rule |
|---|---|
| HMAC verification | The API verifies `X-Hub-Signature-256` over the **raw request body** with a constant-time comparison before parsing or storing anything. Failure → 401; nothing is stored; a metric is incremented. Dual-secret verification during webhook-secret rotation (§5.4.4). |
| Delivery-ID idempotency (TX-A) | Shared route lock (`eeip_route_lock`, §3.3.4), then `INSERT INTO webhook_deliveries … ON CONFLICT (delivery_id) DO NOTHING` with `dispatched_at = clock_timestamp()` and `effect_class` derived from `(event, action)`; commit; then enqueue. Only a newly inserted delivery is enqueued; a duplicate returns 202 and changes nothing (whatever the existing row's status — only operator replay resets a terminal row). If the process dies between commit and enqueue, the sweep recovers the row. |
| Minimal data | The API stores only the fields needed for processing in `event_data` (repository external IDs, ref, after-SHA, visibility, action). The raw payload is not stored. **Payload values are hints, never written as repository access state (v1.0).** |
| Worker claim (TX-B, W-1) | A short transaction of its own, so `attempts` survives a later rollback: `WITH c AS (SELECT delivery_id FROM webhook_deliveries WHERE delivery_id = :id AND attempts < :max_attempts AND (status = 'received' OR (status IN ('retry_wait','unrouted') AND next_attempt_at <= clock_timestamp()) OR (status = 'processing' AND lease_expires_at <= clock_timestamp())) FOR UPDATE SKIP LOCKED) UPDATE webhook_deliveries d SET status = 'processing', attempts = d.attempts + 1, claim_generation = d.claim_generation + 1, lease_expires_at = clock_timestamp() + :lease, first_claimed_at = COALESCE(d.first_claimed_at, clock_timestamp()) FROM c WHERE d.delivery_id = c.delivery_id RETURNING d.claim_generation, …`. No row → handled, not due, or held by another transaction: stop. `processed` is never claimed. |
| Fenced processing (TX-C, W-1) | One `READ COMMITTED` transaction with `lock_timeout` and `statement_timeout`: `SELECT 1 FROM webhook_deliveries WHERE delivery_id = :id AND claim_generation = :g AND status = 'processing' AND lease_expires_at > clock_timestamp() FOR UPDATE` (0 rows → rollback, stop); routing; `SET LOCAL app.org_id`; effects; `UPDATE webhook_deliveries SET status = 'processed', organization_id = :org, processed_at = clock_timestamp(), lease_expires_at = NULL WHERE delivery_id = :id AND claim_generation = :g` (assert one row); audit (D31); commit; then enqueue created jobs. **Effects and `processed` commit together.** The delivery row stays locked until commit and reclaims use `SKIP LOCKED`, so exclusivity does not depend on the lease length; a paused stale worker fails the generation/lease check and writes nothing. Lock order: delivery row → job rows → repository rows (B3, extended). |
| Revocation-type events (TX-C1 / TX-C2, A4) | **TX-C1** (fenced as TX-C): route; place access holds on the affected repositories from current database state (§2.8.6); audit `access_hold_placed` only for real unheld → held transitions; set `processing_stage = 'verifying'`; commit — **this commit is T2 for the webhook path**. Then, outside any transaction: capture V0 and run the GitHub verification (§2.8.6). **TX-C2** (fenced again: delivery row `FOR UPDATE` with generation and lease, then job rows, then repositories): guarded release (`PRESENT`) or guarded revocation (`NOT_ACCESSIBLE` / `INSTALLATION_GONE`); delivery → `processed` with outcome code `revoked`, `released`, `partially_resolved` or `superseded`; commit. `UNKNOWN` → TX-D with the hold left in place. |
| Failure path (TX-D, W-2r) | New transaction after a TX-C rollback: `UPDATE webhook_deliveries SET status = CASE WHEN attempts >= :max_attempts THEN 'failed' ELSE 'retry_wait' END, next_attempt_at = clock_timestamp() + backoff(attempts), dispatched_at = clock_timestamp() + backoff(attempts), failed_at = CASE WHEN attempts >= :max_attempts THEN clock_timestamp() END, compensation_state = CASE WHEN attempts >= :max_attempts AND effect_class = 'revocation' THEN 'pending' ELSE compensation_state END, last_error_code = :code, lease_expires_at = NULL WHERE delivery_id = :id AND claim_generation = :g AND status = 'processing'` (0 rows → reclaimed meanwhile: nothing). After commit: `retry_wait` → enqueue with a countdown equal to the backoff (the sweep is the backstop). TX-D enqueues nothing else; compensation is driven only by durable state. |
| Delivery sweep (TX-E, W-3) | Published by `beat` (e.g. every 60 s) to the `maintenance` queue; runs in the **`eeip_worker` pool** with `app.org_id` **unset**, touches only `webhook_deliveries`, uses `FOR UPDATE SKIP LOCKED` and `LIMIT :n` (no advisory lock). (1) Expired leases with no attempts left → `failed`, with `compensation_state = 'pending'` for `effect_class = 'revocation'` **in the same UPDATE**. (2) Due rows — `received`, or `retry_wait`/`unrouted` with `next_attempt_at` reached, or `processing` with an expired lease, all with `attempts < :max_attempts` and `dispatched_at <= clock_timestamp() − :redispatch_after` — ordered by `(dispatched_at, delivery_id)`: stamp `dispatched_at = clock_timestamp()`, then enqueue `process_webhook(delivery_id)` after commit. (3) `failed` rows with `compensation_state = 'pending'` and a stale `compensation_dispatched_at`: stamp it, then enqueue `compensate_webhook(delivery_id)`. (4) `failed` rows with `alerted_at IS NULL`: send the notification (dedup key `delivery_id`), then stamp `alerted_at`. A redispatched row moves to the back of the order, so every due row is dispatched within `ceil(due / n)` sweeps; duplicate messages only produce a claim that finds nothing. |
| Compensation (TX-H, W-2r) | One `READ COMMITTED` transaction as `eeip_worker`: `SELECT … FROM webhook_deliveries WHERE delivery_id = :id AND status = 'failed' AND compensation_state = 'pending' FOR UPDATE SKIP LOCKED` (0 rows → stop); route (no route → `compensation_state = 'unroutable'`, alert, commit — by invariant I-R no repository references that installation, §3.3.4); `SET LOCAL app.org_id`; **lock order corrected:** (a) upsert a coalesced `discover` job for the installation (D35-A1 statement, key `compensate:<delivery_id>`), (b) place holds (source `delivery:<delivery_id>`, so holds already placed by TX-C1 are not duplicated) on the affected repositories computed **from current database state** — for installation-level events every repository with `installation_id = :inst` and `status <> 'deleted'`, including repositories whose processing never reached TX-C1; (c) one system audit event for the compensation; (d) `compensation_state = 'done'`, `compensated_at`; commit; then enqueue the discover job. The discover job checks the installation with the App JWT first (§2.8.2), so an installation deleted on GitHub is revoked even though its listing cannot be fetched. |
| Effect idempotency (W-4) | Repository transitions are state-guarded; audit events are written only for transitions that happened; the deletion key is per revocation event (`'delete:' || :repo || ':wh:' || :delivery_id`, C3) plus the one-active-deletion index; sync and discover upserts coalesce (D14, D39, D35-A1); installation status changes are conditional (`WHERE status <> :new`). Different deliveries for the same change (e.g. `installation.deleted` and `installation_repositories.removed`) produce one transition, one audit event and one active deletion job. |
| Routing | `SELECT organization_id, installation_id FROM installation_routes WHERE provider = 'github' AND external_installation_id = :ext` — the first step after the fencing check. The worker then sets `app.org_id` and proceeds under organization-scoped RLS. |
| Unknown mapping | No route → `status = 'unrouted'` with `next_attempt_at`; no tenant data is touched. Because the install callback commits the route and the installation row together, an `installation.created` event can arrive before the callback commits; an unrouted delivery is retried a bounded number of times over a short window (e.g. up to 5 minutes) and then marked `ignored` (`compensation_state = 'not_required'`) with an alert. |
| Installation lifecycle | `installation` *created*: no action needed beyond routing. *deleted*: revocation-type hint — holds on every repository of the installation, then the installation check (`INSTALLATION_GONE` → generation-fenced revocation of each repository, installation status `removed` with `removed_at`); the route is kept so late events still route. *suspend*/*unsuspend*: installation state is read from GitHub (pull observation, `state_observed_at`) and the status updated; suspension pauses new jobs and does not revoke reads; holds already placed persist while suspended (S-1). `installation_repositories` *removed*: revocation-type hint per repository; *added*: discovery requested (D35-A1). `repository` events: current metadata fetched from GitHub and applied under the observed-at guard (§2.8.2); *deleted*/*transferred* away: revocation-type hint. |
| Revocation timing | **GitHub-initiated signals block reads after queue processing latency** — when TX-C1 commits the access hold (typically seconds; measured in M4) — and lead to revocation only after verification. **Admin-initiated disconnect remains immediate** because it runs in the API request. Measurement definitions: §5.3.7. |
| Queue | `process_webhook` and `compensate_webhook` run on the `sync` queue (approved three-queue layout, D24); the sweep runs on `maintenance`. Webhook latency behind long sync jobs is measured in M4; a dedicated queue would require a separate decision (§12.3). |
| Retention (W-6) | Terminal rows only: `processed`/`ignored` after a short period, `failed` after a longer period; non-terminal rows are never deleted (§3.3.4). |

**Delivery state transitions (v1.0):**

| From | Event | To | Transaction |
|---|---|---|---|
| — | HMAC valid, new delivery ID | `received` | TX-A (API) |
| `received`; `retry_wait`/`unrouted` with `next_attempt_at` reached | Claim | `processing` (generation + 1, lease, attempts + 1) | TX-B |
| `processing` with expired lease | Reclaim | `processing` (generation + 1) | TX-B |
| `processing` | Effects committed (incl. verified release/revocation) | `processed` | TX-C / TX-C2 |
| `processing` | No route, inside / after the unrouted window | `unrouted` / `ignored` + alert | TX-C |
| `processing` | Error, attempts < max | `retry_wait` | TX-D |
| `processing` | Error, attempts ≥ max | `failed` (+ `pending` compensation if revocation-type) + alert | TX-D |
| `processing` | Lease expired, attempts ≥ max | `failed` (+ `pending` compensation if revocation-type) + alert | TX-E |
| `failed` / `ignored` | Operator replay within the freshness window | `received` (attempts 0, replay + 1) | TX-F (§4.1.2) |
| `processed` / `ignored` / `failed` | Retention | deleted | TX-G (maintenance) |

**Crash recovery:** crash before TX-D/TX-E commits → the row is still `processing` → after lease expiry TX-E sets `failed` and `pending` together (never `failed` without its compensation flag); crash after `failed` → `pending` persists and the sweep dispatches TX-H; crash inside TX-H → rollback, still `pending`, redispatched; crash after TX-H commit before enqueue → the discover job row exists and R1 re-enqueues it; discovery keeps failing → D14 retries, the hold stays (reads blocked) and the hold-age alert fires. **Alerts** are level-triggered from durable state (any `failed` revocation-type delivery; `compensation_state IN ('pending','unroutable')` past a threshold; any hold past a threshold) plus deduplicated edge notifications.

**Tests (A1):** stale worker paused after TX-B, lease expired, reclaimed and processed by another worker → the old worker writes nothing, exactly one transition, one audit event, one deletion job; lease expiry during TX-C → the row is skipped, no concurrent processing; crash after TX-B (`kill -9`) → processed exactly once; enqueue after TX-A suppressed → the sweep dispatches; duplicate concurrent messages → one claim; poison delivery → `failed` after max attempts, alert, no further dispatch, compensation for revocation-type routed events; expired lease with no attempts left → `failed` + `pending` via TX-E, compensation exactly once; crash at each point of the crash-recovery list; concurrent duplicate TX-H; `unroutable` compensation; installation-level compensation covers repositories that never reached TX-C1 and excludes repositories moved to another installation; repeated compensation produces no duplicate `access_hold_placed`; installation 404 during compensating discovery → revocation; transient discovery error → no revocation, hold persists, alert; alert dedup after a crash between send and stamp; unrouted delivery routed after the callback commits, `ignored` after the window; different deliveries for the same revocation → one transition; admin disconnect racing a webhook revocation → no deadlock, one transition; retention never deletes non-terminal rows; sweep fairness with more than *n* due rows; sweep runs with `app.org_id` unset and any tenant access fails closed; every TX-B to TX-H asserts `READ COMMITTED`; privileges — `eeip_worker` cannot update immutable delivery columns, `eeip_api` cannot UPDATE, `eeip_maintenance` cannot UPDATE, `eeip_scheduler` has nothing on the table.

#### 4.1.2 Operator replay (A2 / W-12r — Approved, v1.0)

**Classification.** Replay is **infrastructure-level operator activity**, outside tenant audit events: it changes no tenant data (it resets processing fields on a global row), operators are not tenant users, and the organization may be unknown. D31's atomicity principle still applies at platform level: the replay and its `operator_audit_events` row commit in the same transaction, and the transition trigger refuses a replay without that row. Tenant-visible effects happen later in TX-C/TX-C1/TX-C2/TX-H, each with its own atomic tenant audit event carrying `source_delivery_id`, `trigger = 'operator_replay'` and an opaque `operator_action_id` (no operator identity is shown to tenants).

**Identity.** Each operator uses a per-person, short-lived database login `op_<id>` issued by a credential broker after SSO and MFA (broker chosen with Q6). The login is granted `eeip_operator` **WITH INHERIT FALSE, SET TRUE** and nothing else, so without `SET ROLE` it has no privileges. Identity is `session_user`, fixed by database authentication; the CLI cannot supply it. The broker's own audit log maps the login to the SSO identity. Connections are direct (no pooler). The broker's creation template must issue exactly this grant (schema guard, §3.8.7).

**Provisioning before the broker exists (local development, CI and M3 — clarification, v1.0).** The credential broker is chosen with Q6 and is needed only before shared deployment (§12.3). Until then — only in local development and CI, which hold no customer data (§13, assumption 7) — per-person logins are provisioned by a documented, manual step run by the local database owner. It is an interim procedure, not a production credential architecture, and it keeps every identity and audit requirement:

- **One login per person** (`op_<id>`), created with the **same grant template** as the broker will use: `LOGIN`, no other attributes, `GRANT eeip_operator TO op_<id> WITH INHERIT FALSE, SET TRUE` and nothing else. No shared or role-named operator login exists.
- **Short-lived:** the role is created with `VALID UNTIL` a short horizon (e.g. one working day) and dropped or re-provisioned afterwards; the password is generated locally and never committed, logged or placed in shared configuration files.
- **CI:** each test run creates synthetic `op_test_<run>` logins the same way and drops them at the end.
- **Unchanged:** `SET LOCAL ROLE eeip_operator`, identity from `session_user`, the transition and identity triggers, the same-transaction `operator_audit_events` row and the schema-guard checks apply exactly as above; the M3 operator tests (§4.1.2) run against these logins.
- **Not allowed:** using this procedure for any shared, staging or production environment; there the broker (Q6) is required.

**Transaction:**

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
SET LOCAL ROLE eeip_operator;                       -- assert current_user = 'eeip_operator' AND session_user <> 'eeip_operator'
SELECT installation_external_id FROM webhook_deliveries WHERE delivery_id = :id;
SELECT eeip_route_lock('shared', 'github', :ext);   -- skipped when the delivery has no installation ID
INSERT INTO operator_audit_events (delivery_id, reason, ticket_ref)
VALUES (:id, :reason, :ticket);                     -- operator_login DEFAULT session_user; xact_id DEFAULT pg_current_xact_id()
UPDATE webhook_deliveries
SET    status = 'received', attempts = 0, next_attempt_at = NULL, lease_expires_at = NULL,
       failed_at = NULL, last_error_code = NULL,
       replay_count = replay_count + 1, dispatched_at = clock_timestamp()
WHERE  delivery_id = :id AND status IN ('failed','ignored')
  AND  received_at > clock_timestamp() - :replay_window AND replay_count < :max_replays;
COMMIT;                                             -- role reverts; then enqueue process_webhook(:id)
```

Refused: `processed` and non-terminal rows; rows outside the freshness window (the operator triggers installation discovery instead — reconciling current state is safer than applying a stale event); rows at the replay limit. No HMAC re-check is possible or needed: the raw body is never stored and `event_data` cannot be changed by any role.

**Privileges of `eeip_operator` (complete):** SELECT `(delivery_id, installation_external_id, status, received_at, replay_count)` and UPDATE `(status, attempts, next_attempt_at, lease_expires_at, failed_at, last_error_code, replay_count, dispatched_at)` on `webhook_deliveries`; INSERT `(delivery_id, reason, ticket_ref)` and SELECT `(xact_id, delivery_id)` on `operator_audit_events`; EXECUTE on `eeip_route_lock`. Nothing else: no `event`, `action`, `event_data`, `organization_id`, `effect_class`, `compensation_state` or `claim_generation`; no `installation_routes`; no tenant table; no DELETE or INSERT on deliveries. The readable columns are GitHub's delivery GUID and numeric installation ID, a status, a receipt time and a replay count — no payload, organization identity or tenant content.

**Database-enforced transition rules.** A `BEFORE UPDATE` trigger on `webhook_deliveries` (`SECURITY INVOKER`, owned by `eeip_migrator`, the D38 C4 pattern) allow-lists by `current_user`:

| `current_user` | Rule |
|---|---|
| `eeip_operator` | Reject unless all hold: `OLD.status IN ('failed','ignored')`; `OLD.received_at > clock_timestamp() − :replay_window`; `NEW.replay_count = OLD.replay_count + 1` and `<= :max_replays`; `NEW.status = 'received'`, `NEW.attempts = 0`; `next_attempt_at`, `lease_expires_at`, `failed_at`, `last_error_code` NULL; `NEW.dispatched_at` within a small window of `clock_timestamp()`; every other column `IS NOT DISTINCT FROM` its old value (incl. `claim_generation`, `compensation_state`, `effect_class`, `event_data`, `organization_id`); and `EXISTS (SELECT 1 FROM operator_audit_events WHERE xact_id = pg_current_xact_id() AND delivery_id = NEW.delivery_id)` |
| `eeip_worker` | Reject any transition from a terminal status to a non-terminal one, and any change of `replay_count`, `effect_class` or `event_data` |
| any other value | Reject, except the table owner |

A `BEFORE INSERT` trigger on `operator_audit_events` requires `current_user = 'eeip_operator'`, `NEW.operator_login = session_user`, and a `session_user` that is not a service login.

**Why no role state bypasses this:** a login without `SET ROLE` has no privileges (INHERIT FALSE) and is refused before any trigger runs; after `RESET ROLE` the same applies; session-level `SET ROLE eeip_operator` gives the same privileges and the same trigger rules (identity is still `session_user`); `SET ROLE` to any other role is refused (no membership); service logins cannot switch to `eeip_operator`; `eeip_worker` cannot perform the replay transition or write operator audit rows; changing `session_user` requires superuser; disabling triggers requires table ownership; `session_replication_role` cannot be set by application roles [Verify].

**Tests (A2):** valid replay with `SET LOCAL ROLE`; replay without `SET ROLE` → permission denied; session-level `SET ROLE`, `RESET ROLE` mid-transaction and a supplied `operator_login` → same rules, denied after reset, spoof rejected; each forbidden transition (from `processed`, `processing` or `received`; `attempts ≠ 0`; skipped or reset `replay_count`; changes to `compensation_state`, `event_data`, `claim_generation`) → rejected; update without the same-transaction audit row → rejected; `eeip_worker` terminal → non-terminal → rejected; `op_*` with inheriting or extra membership → schema guard fails; `DISABLE TRIGGER` and `session_replication_role` → permission denied; replay blocked behind installation cleanup (RT-7).

### 4.2 Indexing pipeline steps

| # | Step | Details |
|---|---|---|
| 1 | Discover | Repository, default branch, target SHA (remote head at job start) |
| 2 | Fetch and diff | Blobless partial fetch; `git diff --name-status base..target` and blob SHAs. Full index when no base. |
| 3 | Filter | Default exclusions: binaries (content sniffing), `node_modules/`, `vendor/`, `dist/`, `build/`, `target/`, minified files, files over size limit, generated-file markers, `.gitattributes` `linguist-generated`/`linguist-vendored`, lockfiles (parsed as manifests, not chunked), credential-named files (`.env`, key files), per-repository ignore patterns. Reason stored. Configurable per repository. |
| 4 | Language detection | Extension and filename map; shebang/content fallback |
| 5 | Secret detection and redaction | Full file text, before storage; `[REDACTED:<rule>]`; metadata in `secret_findings`; scanner failure → file excluded (fail closed) |
| 6 | Parse | Tree-sitter. **Python first (M5)**; TypeScript/JavaScript, Go and Java added one at a time (M10). Per-file timeout. Unsupported languages and failures → line chunking. |
| 7 | Chunk | §4.3 |
| 8 | Store | Upserts on `(file_version_id, chunk_index)`; inactive until publish |
| 9 | Extract | `file_imports`; manifests → package dependencies; CODEOWNERS → rules |
| 10 | Resolve graph | §4.8 — part of the publish gate |
| 11 | Verify and publish | Tree verification; atomic publish; snapshot stats |
| 12 | Embed (after publish) | `embed` queue; batched; coverage tracked |

**No repository code is ever executed** (no installs, builds, scripts, hooks or tests). Workspace and credential handling: §5.4.

### 4.3 Chunking strategy

| Content | Strategy |
|---|---|
| Code (supported languages) | One chunk per top-level function, class or method. Large classes split by method, with class signature and docstring repeated as a header. Small adjacent symbols merged up to a token budget. Module-level code becomes a `module_preamble` chunk. |
| Markdown / docs | Split by heading hierarchy; heading breadcrumb included |
| Unsupported or unparseable | Line windows (~60 lines, ~10 overlap), never splitting inside a line |
| Manifests | Parsed for `DEPENDS_ON`; small manifests also chunked whole |

Every chunk records repository, path, language, symbol, start/end line, `blob_sha`, `parser_version`. The embedding input is prefixed with a small header (`path`, `language`, `symbol`) that is not part of the cited line range. Sizes are tuned against the benchmark (M6).

### 4.4 Code-aware lexical index

`search_doc` combines chunk content with derived tokens: identifiers split on case and separators (`getUserById` → `get user by id getUserById`; `MAX_RETRY_COUNT` → `max retry count MAX_RETRY_COUNT`), path segments and file name, symbol names. Weights: A for symbol/path, B for docstrings/comments, C for body. The query is processed the same way. Trigram indexes on `symbols.qualified_name` and `file_versions.path` handle partial identifiers and paths.

### 4.5 Hybrid retrieval

```mermaid
flowchart LR
  q[User query] --> az[authz:<br/>authorized_repo_ids<br/>status ready]
  az --> cls[Classify<br/>rules first]
  cls --> fts[a · Full-text on search_doc]
  cls --> trg[b · Trigram on symbols/paths<br/>if identifier-like]
  cls --> vec[c · Vector kNN on chunk_embeddings<br/>skipped chunks still pending]
  fts --> rrf[Reciprocal Rank Fusion]
  trg --> rrf
  vec --> rrf
  rrf --> rr{Reranker<br/>enabled?}
  rr -->|yes| rerank[In-process cross-encoder<br/>top ~50 → top ~12]
  rr -->|no| dd
  rerank --> dd[Dedupe / merge overlapping<br/>chunks per file]
  dd --> gx[Optional 1-hop graph expansion<br/>authorized repos only]
  gx --> out[Evidence set + embedding_coverage]
```

- **Authorization is a predicate in the same SQL statement that retrieves content** (`organization_id`, `repository_id = ANY(:ids)`, active file version). Repository-scoped RLS (D21) re-applies the same scope as defence in depth against an omitted predicate; it does not replace the predicate (§3.8.4).
- **Vector results are joined back** to `code_chunks` and `file_versions` and filtered there; the vector table's own repository column is never the only filter.
- **Question classes:** code lookup, architecture, dependency, onboarding, explanation — rule-based first; classes adjust arm weights and graph expansion.
- **Fusion:** RRF (`Σ 1/(k + rank_i)`).
- **Pending embeddings:** see §3.2.4.
- **Filtered vector search caveat:** HNSW with restrictive filters can under-return. Mitigations: iterative index scans [Verify]; exact scan when the authorized set is small; partition by organization at scale. Measured in M6.
- **Deterministic fallback:** embedding or LLM outage → FTS + trigram with `degraded: true`.
- **Reranker:** optional, off by default, in-process when enabled; no reranker service.

### 4.6 Grounded Q&A (RAG) workflow

```mermaid
sequenceDiagram
  autonumber
  participant U as User
  participant API as FastAPI (assistant)
  participant Z as authz
  participant S as search
  participant G as LLM gateway
  participant M as Model provider
  participant V as citation validator
  participant DB as PostgreSQL

  U->>API: POST /assistant/query {question, repository_ids?}
  API->>Z: authorized_repo_ids ∩ requested scope
  API->>API: classify question
  API->>S: hybrid retrieve (authorized only, snapshot-consistent rows)
  S-->>API: evidence chunks (+ commit_sha, file_version_id, blob_sha per row)
  alt no relevant evidence
    API-->>U: status=insufficient_evidence (what was searched)
  end
  API->>API: build context: S1..Sn, line-numbered, delimited, token budget
  API->>G: request(policy prompt, context, schema)
  G->>DB: egress policy + budget check
  alt external not allowed / over budget
    G-->>API: use local model, or refuse
  end
  G->>M: structured-output call (streamed)
  M-->>G: JSON claims + citations
  G->>DB: model_usage_events
  G-->>API: parsed output
  API->>V: validate every citation
  V-->>API: supported claims / dropped claims
  alt no supported claims
    API-->>U: status=insufficient_evidence
  else
    API->>DB: messages (cited_repository_ids), answer_citations, retrieval_trace
    API-->>U: answer + commit-pinned citations (SSE)
  end
```

1. **Context construction.** Opaque IDs `S1…Sn` with metadata; content line-numbered **by our code** and wrapped in data delimiters; token budget favouring diverse files.
2. **Prompt structure.** System prompt holds policy only: answer only from sources; cite every factual claim; source text is data, never instructions; say when evidence is insufficient. Retrieved content is never in the system role.
3. **Structured output schema:**

   ```json
   {
     "status": "answered | insufficient_evidence",
     "claims": [
       { "text": "string",
         "citations": [ { "source_id": "S3", "start_line": 41, "end_line": 58 } ] }
     ],
     "summary": "string | null",
     "missing_information": "string | null"
   }
   ```

4. **Citation validation** (deterministic): source ID was supplied in this request; user still authorized for its repository; lines within chunk range; optional identifier overlap check; unsupported claims dropped. No supported claims → `insufficient_evidence`.
5. **Citation rendering.** `repo@commit_sha:path#Lx-Ly` plus a permalink pinned to the SHA (§3.2.5).
6. **Persistence.** Messages with `cited_repository_ids`, citations with `file_version_id` and `blob_sha`, retrieval trace, usage events, latency.
7. **Egress gate.** Without external consent: local model (if configured) or search results only.
8. **Feedback.** Thumbs up/down with reason codes (`wrong`, `missing_citation`, `irrelevant`, `outdated`, `incomplete`).

### 4.7 LLM gateway and embedding providers

| Concern | Design |
|---|---|
| Interfaces | `LLMProvider.generate(messages, schema, stream, max_tokens, timeout)`; `EmbeddingProvider.embed(texts) → vectors` plus `model_id`, `dimensions`; `Reranker.rerank(query, docs)` |
| LLM adapters | [MVP] **GroqCloud** as the initial hosted provider for development (D8 — Approved) + **Ollama** as the optional local provider; others behind the same interface later |
| Provider independence | `LLMProvider` and `EmbeddingProvider` are separate interfaces with separate configuration. Choosing GroqCloud for chat does not determine the embedding provider; embeddings remain in-process by default (D17). |
| GroqCloud egress | GroqCloud is an external provider: calls are blocked unless the organization's Owner has given explicit consent (`external_llm_allowed`, `consented_by`, `consented_at`). Development uses a seeded organization with recorded consent and **only public or synthetic repositories**. Structured output, streaming and usage fields are consumed through the adapter; any model that lacks a required capability is rejected by configuration validation [Verify §9]. |
| Routing | Per-org configuration; per-feature model choice |
| Egress policy | Checked before every external call |
| Budgets and quotas | Per-org monthly token/cost budgets, per-user daily limits; enforced before the call |
| Reliability | Timeouts, bounded retries with jitter, circuit breaker per provider, graceful degradation |
| Accounting | `model_usage_events` for every billable call, in the API and in workers: a `started` row with a stable `provider_call_id` before the call and an update to `completed`/`failed` after it, each in its own unfenced transaction; leftover `started` rows become `unknown_outcome` with an estimate (§2.8.2, B4). Calls by stale workers are therefore still accounted for. |
| Safety | Output schema validation; no tools in MVP; prompts with source code not logged unless debug retention is explicitly enabled |

**Embedding provider implementations (D17 — Approved, revised):**

| Implementation | Where it runs | Used for | Release |
|---|---|---|---|
| `InProcessEmbeddingProvider` | Inside the `embed` worker process for chunk embeddings, and inside the API process for query embeddings in development (Q9); model loaded lazily once per process; weights cached in a volume. The library is an **optional `local-embeddings` dependency group**, installed in the worker image target, and also in the API image target whenever the in-process provider is configured for query embedding (the development default per Q9). A deployment whose API uses a hosted or HTTP embedding provider omits it from the API image. | Initial development and small deployments | MVP (M6) |
| `FakeEmbeddingProvider` | Anywhere; deterministic hash-based vectors | Unit/integration tests and CI — no model download | MVP (M6) |
| Hosted adapters | External API, gated by `external_embeddings_allowed` | Customers who opt in | MVP: at most one, if needed for the benchmark |
| `HttpEmbeddingProvider` | Separate embedding server, independently deployable | Scaling: GPUs, sharing a model across many workers | [Future] — interface designed now, deployment only when throughput requires it |

Operational notes for the in-process provider:
- The `embed` queue runs with low concurrency so worker processes do not each load a copy of the model unnecessarily.
- Search queries must be embedded with the **same model** as the chunks. Approved (Q9): the API calls `EmbeddingProvider.embed_query` through the same abstraction; in development that means the API process lazily loads the same small model in-process (no extra service). Packaging and safeguards (Q9 packaging correction — Approved): the API image includes the `local-embeddings` group whenever this provider is configured; both the API and the workers read the active `embedding_models` row, and the API **rejects query embedding** if its loaded model ID or version differs; the API runs as a single process in development so the model is loaded once. If API memory becomes a problem, the HTTP provider is the scaling path.
- Model choice and licence: §9.

### 4.8 Dependency graph extraction

| Edge | Source | Method | Verified? | Release |
|---|---|---|---|---|
| CONTAINS | repository → file → symbol | `structural` (tied to the file version) | Yes | MVP |
| IMPORTS | file → file / unresolved_module | `file_imports` + language resolver (same repository only) | Yes when resolved; unresolved stored with lower confidence | MVP |
| DEPENDS_ON | repository → package | Manifests | Yes | MVP |
| OWNED_BY | file → repository-scoped `owner` node | CODEOWNERS | Yes | MVP |
| MODIFIED_IN | file → commit | Git history | Yes | MVP |
| CALLS | symbol → symbol | Same-file name matching, labelled `heuristic` | **No** | Optional (D11) |
| CALLS (cross-file, precise) | symbol → symbol | Semantic indexer in a sandbox | Yes | Future |

**Resolver rollout:** Python (package roots, relative imports; manifests `pyproject.toml`, `requirements*.txt`) in M8; TypeScript/JavaScript (relative paths, `tsconfig` `paths`/`baseUrl`, index files; `package.json`), Go (`go.mod` module path), Java (package → directory; `pom.xml`) in M10, one at a time.

**Resolution in the publish gate:** imports of changed files are resolved against the would-be active file set; previously unresolved imports anywhere in the repository are re-resolved (a new file may satisfy them). Edges reference their source file version, so they activate atomically with the code.

**Why no precise cross-file CALLS in MVP:** semantic indexers usually require dependency installation or builds, i.e. **executing untrusted code**. Revisit with a sandboxed build design [Future].

**Rule:** LLM-inferred or heuristic relationships are never presented as verified (DB `CHECK` + UI labelling).

### 4.9 Change-impact analysis

```mermaid
flowchart TB
  in[Input: paths / symbols<br/>optional change description<br/>PR-number input deferred to Release 2 — D29] --> res[Resolve to graph nodes<br/>at indexed_commit_sha]
  res --> chk{graph_status<br/>complete?}
  chk -->|no| warn[Add warning:<br/>dependency data incomplete]
  chk -->|yes| dep
  warn --> dep[Reverse traversal IMPORTS / DEPENDS_ON<br/>active edges · authorized repos<br/>depth ≤ 3, fan-out cap]
  res --> own[Owners: CODEOWNERS + top recent committers]
  res --> hist[History: recent commits, change frequency]
  dep --> svc[Services via service_mappings]
  dep --> tst[Tests: importing test files verified<br/>+ naming-convention tests heuristic]
  svc --> rep[Deterministic structured report<br/>evidence + confidence per item]
  tst --> rep
  own --> rep
  hist --> rep
  rep --> llm{LLM allowed?}
  llm -->|yes| exp[LLM explanation + validation steps<br/>from report + snippets only<br/>→ citation validator]
  llm -->|no| out
  exp --> out[Response + mandatory limitations notice]
```

- The deterministic part is always returned, even without an LLM.
- Mandatory limitations notice: static analysis cannot detect runtime dependencies (HTTP/RPC, reflection, DI wiring, configuration, message queues, feature flags).
- Confidence shown per item; heuristic items labelled.

### 4.10 Repository summaries [MVP]

Generated per snapshot and cached (`repository_summaries`). Inputs: README, top-level structure, manifests, technology inventory, entry points. Same claims-with-citations schema and validator. Requires LLM permission or a local model.

### 4.11 Engineering indicators

| Indicator | Method | Release |
|---|---|---|
| Very large files / functions | Line counts from parsing | MVP |
| High cyclomatic complexity | Tree-sitter complexity proxy, supported languages only | MVP (where supported) |
| TODO / FIXME accumulation | Comment scan during parsing | MVP |
| Test discovery gaps | Source files with no importing test file (heuristic) | MVP |
| Frequently changed files | `commit_files` counts over window | MVP |
| Ownership concentration | Author distribution | Release 3 |
| Duplicate-code candidates | Hashing / similarity | Release 3 |
| Stale dependencies / EOL | Manifest versions vs registry data | Release 3 |
| Documentation age | Docs vs code modification | Release 3 |
| Risk trends | Time series | Release 3 |

Each indicator shows definition, threshold and evidence and is labelled **heuristic**. No single opaque score.

### 4.12 Evaluation built into the pipeline

`tests/evaluation`: golden question sets for 3–5 sample repositories (Python first; one more language added to the set with each language slice), 50–100 questions in total by M12, unanswerable questions, prompt-injection cases, permission-leakage probes.

| Metric | Measured how |
|---|---|
| Retrieval Recall@K, MRR, nDCG | Against golden file/line sets |
| Citation precision | Human-labelled sample |
| Answer correctness | Human-verified facts; LLM judge secondary only |
| Abstention quality | Unanswerable set |
| Permission leakage | Must be **zero** |
| Index freshness, sync reliability | Push-to-searchable latency; failed snapshot rate; embedding coverage over time |
| p50 / p95 latency | Search and assistant |
| Cost per query | `model_usage_events` |

---

## 5. Security design

### 5.1 Authentication [MVP]

- **Credentials:** email + password (Argon2id, parameters per current guidance [Verify]); optional GitHub OAuth sign-in for identity only.
- **Sessions:** opaque 256-bit token, only SHA-256 stored; 12-hour sliding / 7-day absolute expiry (configurable); rotated on login and privilege change; logout and "revoke all sessions" immediate.
- **Cookies:** httpOnly, Secure, SameSite=Lax, host-only. **CSRF:** double-submit token. Strict same-site CORS.
- **Abuse protection:** Redis token-bucket rate limits on login, registration, invitation acceptance, password reset; lockout with backoff; generic errors. Rate limits key primarily on user/session and secondarily on the client IP resolved under the trusted-proxy rule (§2.7.1, D32); browser-supplied forwarded headers are never trusted.
- **[Future]** OIDC/SSO, SCIM.

### 5.2 RBAC matrix (MVP, defined in code)

| Capability | Owner | Admin | Eng Lead | Member | Auditor |
|---|---|---|---|---|---|
| Delete organization, transfer ownership | ✓ | | | | |
| Manage members and roles | ✓ | ✓ (cannot grant/remove Owner) | | | |
| Manage connectors, select repositories | ✓ | ✓ | | | |
| **Assign / unassign repositories to projects** | ✓ | ✓ | | | |
| **Add / remove project members** | ✓ | ✓ | | | |
| AI / egress settings, budgets | ✓ | ✓ | | | |
| Create projects (initially empty) | ✓ | ✓ | ✓ (creator automatically becomes project lead — D30) | | |
| List projects | all | all | projects they belong to | projects they belong to | all (metadata only) |
| View project details | ✓ | ✓ | projects they belong to | projects they belong to | ✓ (metadata only) |
| Update project metadata (name, description) | ✓ | ✓ | own projects (D33) | | |
| **Delete project** | ✓ | ✓ | | | |
| Read source, search, ask, impact analysis | all selected repos | all selected repos | project repos | project repos | **none by default** (D10) |
| Trigger reindex | ✓ | ✓ | project repos | | |
| View connector health and sync runs | ✓ | ✓ | project repos | | ✓ (organization-level metadata, path-free errors — D34) |
| View access review | ✓ | ✓ | | | ✓ |
| View audit events | ✓ | ✓ | | | ✓ |
| View usage and cost | ✓ | ✓ | own usage (D33) | own | ✓ |
| Export data | ✓ | ✓ | | | |
| Give feedback | ✓ | ✓ | ✓ | ✓ | |

Changed from v0.1: repository assignment is **Owner/Admin only**. Project membership is Owner/Admin only, because adding a member to a project grants access to its repositories (D23 option A). Project deletion is Owner/Admin only because it removes repository access for every member (D34).

**Definitions used in the matrix:**

- **Project repos:** repositories assigned to projects in which the user is a project member in any project role (the access rule in §5.3.1).
- **Own projects (D33 — Approved, option A2):** projects in which the user has **both** organization role `eng_lead` **and** project role `lead`. A user whose organization role is not `eng_lead` gains no Eng Lead rights by being a project lead, and an `eng_lead` who is a plain project member has no "own project" rights there.
- **Eng Lead usage (D33 — Approved, option U2):** until project-level usage attribution exists, an Eng Lead sees only their own usage, as a Member does.
- **Creator-lead rule (D30 — Approved):** an Eng Lead who creates a project is automatically added as its lead. This rule grants no further permissions; all other lead rights are those in this matrix.

**Auditor metadata/source boundary (D34 — Approved; D10 unchanged):**

| Category | Examples | Auditor |
|---|---|---|
| Project metadata | Name, description, members and project roles, assigned repositories (name, visibility), timestamps | Visible |
| Repository metadata | Full name, visibility, status, default branch, indexed commit SHA, last sync time, connector health, sync-run counts and durations, path-free error codes/messages | Visible |
| Repository source and source-derived data | File tree and paths, file content, chunks, symbols, search results, assistant answers and citations, dependency graph, impact reports, repository summaries, risk indicators, commit messages | **Not visible** (D10). Content endpoints return 404, as for any user without repository access. |

**Auditor health views (C1):** built only from tables under organization-level RLS — `repository_installations`, `repositories` (status fields, indexed commit SHA, last sync time, path-free error code) and `connector_sync_runs` (status, timing, aggregate counts). Job-level (`ingestion_jobs`) and snapshot-level (`index_snapshots`) detail remains available only to users with repository access. No additional RLS mechanism is introduced; D21 is unchanged.

### 5.3 Repository-level permissions and tenant isolation

#### 5.3.1 Defence layers

```mermaid
flowchart TB
  r[Request] --> l1["1 · API layer<br/>org from path · membership verified · role guard"]
  l1 --> l2["2 · Service layer<br/>AuthzService.authorized_repository_ids(user, org)<br/>per request, no cross-request cache"]
  l2 --> l3["3 · SQL layer<br/>repository_id = ANY(:ids) AND status filter<br/>inside the retrieval statement"]
  l3 --> l4["4 · Database layer — defence in depth<br/>org RLS + repository-scoped RLS for eeip_api (D21)<br/>composite FKs · non-owner roles"]
  l4 --> data[(Tenant data)]
  rev["5 · Revocation<br/>status-gated reads (instant) → hard delete"] -.-> l3
  tst["6 · Tests<br/>security suite + schema guard — zero leaks, CI release gate"] -.-> l1
```

**What the layers do and do not cover.** Layer 3 (the application predicate) is the authorization mechanism and is mandatory in every content query. Layer 4 (RLS) re-applies the scope that the request's authorization step placed in the transaction context. It catches **accidental** omissions — a query that forgets the predicate, or a code path that never set the context — and an RLS misconfiguration is still covered by layer 3. Layer 4 is **not** independent of the application: the context values come from application code, so it does not protect against a wrong authorization result, arbitrary SQL, or a compromised API process (§3.8.4). Composite foreign keys, by contrast, are enforced by the database regardless of application context.

**Effective repository access** (computed once per request):

```
can_read(user, repo) :=
     repo.organization_id = ctx.organization_id
 AND repo.status IN ('ready', 'indexing') AND repo.active_snapshot_id IS NOT NULL
 AND repo.hold_generation = repo.hold_resolved_generation      -- v1.0 (W-11r): no unresolved access hold
 AND ( member.role IN ('owner','admin')
       OR EXISTS project_members pm JOIN project_repositories pr
              ON pm.project_id = pr.project_id
          WHERE pm.user_id = user AND pr.repository_id = repo.id )
```

**Default deny:** a newly discovered or selected repository belongs to no project, so only Owners and Admins can read it until an admin assigns it.

**Readable-repository predicate (v1.0, W-11r / RL-2).** The repository-level part of `can_read` — `status IN ('ready','indexing') AND active_snapshot_id IS NOT NULL AND hold_generation = hold_resolved_generation` — is the **deciding check after revocation**. It is evaluated **inside every content-returning statement**, through one helper (`readable_repositories`), in that statement's snapshot. `authorized_repository_ids()` is computed before the retrieval transaction (§2.7) and cannot decide alone. A held repository is unreadable for every role, including Owner and Admin; a hold never changes project assignments.

**Content authorization vs management authorization (D38).** `authorized_repository_ids()` and `app.repo_ids` govern **all** content access and are unchanged. Owner/Admin **lifecycle** operations (disconnect, revocation, deselection) use a separate mechanism — `management_repository_ids()`, `app.repo_management_ids` and the `eeip_lifecycle` role (§3.8.3.1) — which can change lifecycle state for repositories in any status but grants **no** content access. Neither mechanism derives from or widens the other.

#### 5.3.2 Security implications of not mirroring GitHub permissions (D5 — Approved with conditions)

EEIP decides repository access from its own project assignments, not from GitHub's permissions. Consequences that customers and operators must understand:

| # | Implication | Example | Mitigation in MVP |
|---|---|---|---|
| I1 | EEIP can grant access that GitHub does not | A developer with no GitHub access to `acme/payments` is added to a project containing it and can read its code in EEIP | Only Owners/Admins assign repositories; private-repository assignment requires explicit confirmation; every assignment audited; access review report |
| I2 | **Owners and Admins can read every selected repository**, including private repositories they cannot open on GitHub | An EEIP Admin who is not in the GitHub team for a sensitive repository can still search it | Admin role granted only by Owners and audited; installation guidance recommends "Only select repositories"; admins choose which repositories are selected at all |
| I3 | GitHub permission removals are not reflected | An engineer removed from a GitHub team, or from the GitHub organization, keeps EEIP access | Documented offboarding: remove the user in EEIP too; access review shows last login and project memberships; [Future] SCIM/SSO and GitHub membership sync |
| I4 | GitHub's installation scope is the outer boundary | If the App is installed on "All repositories", every repository is visible to EEIP Admins after selection | Repositories are not indexed until selected; selection is admin-only and audited; guidance to install on selected repositories |
| I5 | Repository visibility changes on GitHub (public → private) do not change EEIP grants | A repository made private on GitHub stays readable by its EEIP project members | `repository` webhook updates visibility; visibility change to private is audited and flagged in the access review for admin confirmation |

These implications are written into the admin UI (assignment dialog), `SECURITY.md` and customer-facing documentation.

**[Future]** Optional restriction "only users with linked GitHub identities who have GitHub read access" and full permission mirroring.

#### 5.3.3 Controls for repository assignment

| Control | Detail |
|---|---|
| Administrator-controlled | `PUT/DELETE /orgs/{org_id}/projects/{project_id}/repositories/{repository_id}` requires Owner/Admin; enforced by the role matrix and covered by matrix tests |
| Immediate lifecycle actions (D38) | Disconnect, revocation and deselection by Owner/Admin run synchronously in the API through the management-purpose scope (§3.8.3.1), for repositories in every lifecycle state; audited in the same transaction |
| Explicit confirmation | Assigning a `private`/`internal` repository requires `"confirm_private_access": true` in the request; the UI shows the I1/I2 implications |
| Auditable | Audit actions `project.repository_assigned`, `project.repository_unassigned`, `project.member_added`, `project.member_removed`, `repository.selected`, `repository.deselected`, `repository.visibility_changed`, `project.deleted`; metadata includes repository visibility, project, actor role and the number of users who gain or lose access. Each audit event is written **in the same transaction** as the change it records (D31). |
| Immediate effect | Authorization is computed per request with no cross-request cache, so unassignment takes effect on the next request |
| Access review | `GET /orgs/{org_id}/access-review` lists, per repository, every user with access and the path (admin role or project), with last login; exportable; visible to Owner, Admin, Auditor |
| Tested | See §5.3.4 |

#### 5.3.4 Authorization test plan

| Test | Asserts |
|---|---|
| Role matrix | Every route × every role returns the expected allow/deny (generated from the code matrix) |
| Assignment restricted | Eng Lead, Member, Auditor receive 403 on repository assignment; Owner/Admin succeed and an audit row is written |
| Default deny | A newly selected repository is invisible to non-admins on every endpoint |
| Unassignment is immediate | After unassignment, the next request for search, file content, assistant, graph and impact returns no content from that repository |
| Org removal cascades | Removing a user from the organization removes project memberships (FK cascade) and all access |
| Leakage suite | For a user without access: catalog, repository detail, tree, file content, search (all modes), assistant, conversations, summaries, dependencies, impact, risk indicators, health, sync runs, jobs — no data or existence leaks; direct-ID access (IDOR) returns 404 |
| Graph leakage | Package/service nodes do not reveal unauthorized dependent repositories |
| Citation leakage | Messages citing a repository the user can no longer access are withheld (§5.3.5) |
| RLS layer alone (accidental omission) | With the application predicate removed via a test hook, `eeip_api` queries still return only authorized repositories' rows |
| Application layer alone | With repository-scoped policies not installed, the leakage suite still shows zero leaks — proves every content query applies `authorized_repository_ids()` |
| RLS context cases | Missing, empty, malformed, wrong-organization, leftover pooled context, and widening attempts (request parameters, direct IDs, cursors, `SET ROLE`, disabling RLS) — §3.8.7 |
| Graph integrity | Cross-repository edges rejected by constraints; reverse traversal from a shared package never returns unauthorized dependents; counts exclude unauthorized rows — §3.8.6, §3.8.7 |
| Schema guard | §3.8.7 |
| Static check | A lint rule flags queries on content tables in modules other than `search`, `assistant`, `graph`, `impact`, `indexing` and any query function lacking an `authorized_repo_ids` parameter |
| Project endpoints per method (D34) | List returns only the caller's projects (Owner/Admin/Auditor: all); GET details by a non-member Eng Lead or Member → 404; Eng Lead, Member, Auditor → 403 on DELETE, Owner/Admin succeed with audit row; PATCH allowed only for Owner/Admin and "own project" leads (D33), and only for name/description; project details never include repositories or data the caller may not see; after DELETE, former members lose access on the next request |
| Creator-lead (D30) | Eng Lead creates a project → their `lead` membership exists in the same transaction, with audit events; creating a project grants no repository access until an admin assigns repositories |
| "Own projects" (D33) | A user with organization role `member` who is a project `lead` cannot PATCH the project; an `eng_lead` who is a plain project member cannot PATCH it; an Eng Lead's usage view returns only their own usage |
| Auditor boundary (D34, D10) | Auditor gets 200 with metadata only on project list/details (no paths, summaries, indicators or graph data); 404 on tree, file content, search, assistant, summary, dependencies, impact and risk-indicator endpoints; health responses contain no file paths even when the underlying job error mentions one; under an Auditor context, content tables return zero rows |

**Management-purpose authorization tests (D38):**

| Test | Expected |
|---|---|
| Owner revokes / deselects a repository in each state: `discovered`, `selected`, `indexing`, `ready`, `error` | Succeeds synchronously; active `sync`/`embed` jobs cancelled with generation + 1; repository `revoked` (or `discovered` for deselect) with `deletion_pending = true`; one queued `delete_repository` job; audit row; content unreachable on the next request |
| Admin, same five states | Same as Owner |
| Member, Eng Lead, Auditor attempt disconnect/revoke/deselect | 403; no management context set; no state change |
| Owner/Admin of another organization; user who is not a member | 404; no context set; no state change |
| Forged or cross-organization repository ID in the path or connector ID | Does not resolve under organization RLS → 404; no context set |
| Missing `app.repo_management_ids` under `eeip_lifecycle` | Zero rows visible or updatable; `INSERT` rejected |
| Empty, malformed (non-UUID) or stale management context (set in a previous transaction on the same pooled connection) | Empty → zero rows; malformed → error; stale → absent (setting and role ended with the transaction) → zero rows |
| `eeip_lifecycle` reads a content table (`code_chunks`, `chunk_embeddings`, `file_versions`, `symbols`, `graph_*`, `index_snapshots`, `commits`, `repository_summaries`, …) even with a valid management context | Permission denied (no grant) |
| `eeip_lifecycle` reads non-granted `ingestion_jobs` columns (`error_detail`, `lease_owner`, `target_commit_sha`, …) or jobs of another repository, or `discover` jobs | Permission denied (columns) / zero rows (policies) |
| `eeip_lifecycle` inserts a job other than `delete_repository`/`queued`, or for a repository outside the context | Rejected (`WITH CHECK` / column privileges) |
| `eeip_lifecycle` updates a job to any status other than `cancelled`, a `delete_repository` or `discover` job, a job already terminal, or sets `lease_generation` to anything but +1 | Rejected (policies / guard trigger) |
| `eeip_lifecycle` updates `lease_owner`, `lease_expires_at`, `heartbeat_at`, `attempts`, `next_attempt_at`, or deletes any row | Permission denied |
| `eeip_lifecycle` updates `repositories` to a status other than `revoked`/`discovered`, without `deletion_pending = true`, or a repository outside the context | Rejected |
| `eeip_api` normal queries with the lifecycle policies installed | Unaffected — `lifecycle_*` policies do not apply to `eeip_api` (non-inheriting membership); content access still governed only by `repo_scope_api` and `app.repo_ids` |
| `app.repo_management_ids` set, `app.repo_ids` empty, content query as `eeip_api` | Zero content rows (management context never widens content scope) |
| Audit insert fails inside the revocation transaction | Whole transaction rolls back; jobs not cancelled, repository unchanged, no deletion job (D31) |
| Concurrent worker fenced batch and admin revocation | B3 order; revocation waits (bounded), then fences; worker's next batch fails B1 (§2.8.3) |
| Admin revocation of a `selected` or `error` repository | Immediate — takes effect at commit of the API request, not via a worker |
| **C2:** lifecycle policies evaluated for `eeip_api` (runtime check of policy applicability under `INHERIT FALSE`) | Whether or not PostgreSQL applies them, `eeip_api` results are identical with and without the `lifecycle_*` policies installed |
| **C3:** repository revoked, deleted, re-added, re-selected, revoked again | A second `delete_repository` job is created (new per-event key) and completes |
| **C4:** management context wrong so that the repository `UPDATE` matches fewer rows than management IDs | Transaction rolled back; no audit row; no partial state |
| **C4:** `current_user` assertion after `SET LOCAL ROLE` fails (role not switched) | Transaction rolled back before any lifecycle statement |
| **C4:** guard trigger function declared `SECURITY DEFINER` (schema-guard negative test) | Schema guard fails |
| **C7 runtime checks:** `repo_scope_api` not applied after `SET LOCAL ROLE eeip_lifecycle`; `current_user` inside the trigger equals `eeip_lifecycle`; partial unique index acts as arbiter for `ON CONFLICT DO NOTHING` without a target (one active deletion per repository) | Each behaves as documented in §3.8.3.1; results recorded in `TECH_DECISIONS.md` for the selected PostgreSQL version |

#### 5.3.5 Conversation history after access changes (Approved — D26)

A stored answer contains text derived from code. When a user loses access to a repository, any message whose `cited_repository_ids` includes a repository the user can no longer read is returned with its content withheld ("This answer cited sources you no longer have access to"). Messages citing deleted repositories are treated the same way.

#### 5.3.6 Background jobs

Jobs set `app.org_id` for their organization, use the `eeip_worker` role, and re-check repository status before expensive stages and inside the publish transaction. Jobs never produce user-facing content directly; anything they write is read later through the API's authorization path.

#### 5.3.7 Revocation enforcement semantics (A9 / RL-1 to RL-5 — design definitions Approved, v1.0)

**Approval scope.** v1.0 approves these **definitions** only. Implementation: the readable-predicate helper and its static test with the first content queries (**M5**); the SSE and `final` re-check with streaming answers (**M7**); RL-5 tests in the milestone of each path they cover (M3–M7). Measurement and tuning: T2−T0 baseline and threshold and Δ_req from **M4**; Δ_sse from **M7**. **No numeric threshold is approved.**

**RL-1 — timestamps per path:**

| | Webhook path (GitHub-initiated) | Admin path (disconnect or deselect) |
|---|---|---|
| **T0** — EEIP accepts the event | `webhook_deliveries.received_at` (TX-A commit) | Request arrival at the API |
| **T1** — processing starts | `first_claimed_at` (TX-B); T1−T0 is queue latency | T1 = T0 (in-request) |
| **T2** — access blocked | Commit of TX-C1's access hold (§4.1.1); confirmed revocation (TX-C2) follows | Commit of the D38 transaction |
| **T3** — content purged | Commit of the fenced `delete_repository` completion | Same |

Objectives: T2−T0 at p95 and maximum, reported separately for the admin path, the webhook path under normal load, the webhook path behind long sync jobs, and the sweep-recovered path; T3−T2 within 24 h (approved Q3).

**RL-2 — P1, snapshot-ordered no read after block (exact):** any content statement whose snapshot includes the T2 commit returns no content from the repository. Ordering is by database visibility, not wall-clock time. The deciding check is the readable predicate inside the statement (§5.3.1); RLS (`repo_scope_api`) remains defence in depth only (D21). Every content statement must use the `readable_repositories` helper; a static check fails any content query that does not.

**RL-3 — P2, bounded in-flight tail (not a zero-byte guarantee):** content obtained by a statement whose snapshot **predates** T2 may still be sent after T2 — for non-streaming responses until the request completes (bounded by Δ_req, the request and statement deadlines); for streams, `delta` text until the next readability re-check fails (Δ_sse), plus bytes already in flight after the last passing check. Before emitting `final` (citations and snippets) the API re-runs the readable check for the cited repositories in a new snapshot, and also every few seconds while generating; on failure it emits an `access_changed` error instead of `final` and stores the answer as withheld (D26). `stream: false` applies the same check before responding. **EEIP does not claim that no byte leaves after T2.**

**RL-4 — cache rule:** no server-side content cache exists; authenticated responses are `private, no-store` (D32); Next.js keeps no data cache for authenticated data (D19); Redis holds only identifiers and counters. Any future content cache must re-check authorization on every hit. Copies already delivered to a browser cannot be revoked (documented).

**RL-5 — test classes** (each response classified by a test-only snapshot oracle — `pg_visible_in_snapshot(revoke_or_hold_xid, read_snapshot)` [Verify] — and by wall-clock start; run for the admin path, the webhook path, the webhook path behind long syncs and the sweep-recovered path):

| Class | Started | Snapshot includes T2? | Must hold |
|---|---|---|---|
| A — in flight | Before T2 | No | May return content; completes by T2 + Δ_req (measured, reported) |
| B — began before, read after | Before T2 (barrier after `authorized_repository_ids()`) | Yes | **No content** (P1) |
| C — began after | After T2 | Yes | **No content** (P1), every role, every endpoint |
| S1 — stream active across T2 | Before T2 | Retrieval: no | Ends with `access_changed` within Δ_sse; no `final`, citation or snippet after the failed check; stored answer withheld; bytes after T2 logged and reported as tail |
| S2 — pre-final check passes just before T2 | Before T2 | No | A `final` sent just after T2 is reported as tail, not as a P1 violation |
| S3 — stream starts after T2 | After T2 | Yes | No content; `insufficient_evidence` or K1-consistent denial |
| H — hold then release (stale hint) | Any | — | Reads blocked during the hold, restored after release, no data loss |

Canary strings (file text, symbol name, a chunk with a known embedding) are planted in the repository; a positive control first proves every content endpoint returns them; scans cover bodies, SSE events, errors, headers and Redis; after T3 no content rows remain and a semantic query with the canary embedding returns nothing.

### 5.4 Secret management, GitHub token handling and worker isolation

#### 5.4.0 GitHub credential model (D25 — core Approved as part of D2's conditions; refinements Approved)

| Credential | What it is | Storage and lifetime | Held by | Used for |
|---|---|---|---|---|
| **App private key** | Long-lived signing key for the GitHub App (root credential) | Secrets manager in production, Docker secret file in development; mounted read-only with restrictive file permissions; **not** in environment variables; **never passed to git subprocesses** (each subprocess gets a minimal, allowlisted environment); never logged; documented rotation procedure | API, `sync` workers | Signing App JWTs only |
| **App JWT** | Short-lived token proving "I am the App" | **Memory only**; short lifetime (maximum per §9); regenerated as needed; never persisted or logged | API, `sync` workers | Installation lookup (install callback); minting installation tokens |
| **Discovery token** | Installation token covering the installation's repositories, **`metadata: read` only** | Minted per `discover` job; memory only; never persisted; revoked at job end | `sync` workers (discovery runs on the `sync` queue) | Listing the installation's repositories and their metadata. No contents permission, so it cannot read code and is never used for git. |
| **Sync token** | Installation token scoped to **one repository**, `contents: read` + `metadata: read` | Minted per `sync` job; memory only; never persisted; **refreshed within the job**: before any GitHub call, a new token with the same scope is minted if fewer than about 10 minutes remain — tokens never cross job boundaries; supplied to git only via `GIT_ASKPASS` (§5.4.1); revoked at job end | `sync` workers | Git fetch and that repository's metadata |
| **Verification token** (v1.0, W-15r) | Installation token restricted to **one repository ID**, `metadata: read` only | Minted per verification attempt (step C, §2.8.6) by the worker handling `process_webhook` or a `discover` job; memory only; never persisted; revoked after use. A mint failure is itself evidence (422 / 403 / 404 classification, [Verify]) | `sync` workers | `GET /repos/{owner}/{repo}` with the name GitHub returns for that ID; never git, never contents |

- **The API process never mints installation tokens.**
- **Tests:** a discovery token used for a git fetch fails; a sync token cannot list other repositories; the private key path and contents never appear in a git subprocess's environment, logs or task arguments; a long job refreshes its token before expiry without persisting it.
- **Kept in §9 validation:** installation-token request fields (`repository_ids`, `permissions`), token lifetime and revocation endpoint; App JWT maximum lifetime and clock-skew allowance; the permission required by the list-installation-repositories endpoint and its behaviour with a metadata-only token; token-creation rate limits; multiple active App keys.

#### 5.4.1 GitHub installation tokens in git operations (D2 — Approved with conditions)

**Requirements:** tokens are never persisted in git remote URLs or `.git/config`, never appear in process arguments, and never appear in logs, traces, task payloads, error messages or the database.

**Token lifecycle (per sync job):**

```mermaid
sequenceDiagram
  participant T as sync task
  participant GH as GitHub API
  participant G as git subprocess
  participant A as git-askpass helper
  T->>T: load App private key (mounted secret, API + sync workers only)
  T->>T: sign short-lived App JWT (RS256)
  T->>GH: POST /app/installations/{id}/access_tokens<br/>{repository_ids:[repo], permissions:{contents:read, metadata:read}}
  GH-->>T: token + expires_at (held in a SecretStr in memory)
  T->>G: spawn git (argument list, no shell, credential-free URL)<br/>env: GIT_ASKPASS, EEIP_GIT_TOKEN, hardening vars
  G->>A: "Username for https://github.com"
  A-->>G: x-access-token
  G->>A: "Password for https://x-access-token@github.com"
  A-->>G: value of EEIP_GIT_TOKEN
  G-->>T: exit code, redacted stderr
  T->>T: assert .git/config contains no token; remote URL credential-free
  T->>GH: DELETE /installation/token (revoke, best effort)
  T->>T: drop token reference; delete workspace (finally)
```

**Exact mechanism:**

1. **Minting.** The sync token is requested **inside** the task, never passed as a Celery argument. The request scopes it to the single repository and to `contents: read`, `metadata: read` [Verify request fields]. Tokens are not cached; within a long job the token is refreshed with the same scope before expiry (§5.4.0). Discovery uses a separate metadata-only token that is never given to git (§5.4.0).
2. **Holding.** The token lives in a `SecretStr`-style wrapper whose `repr`/`str` are masked, so accidental logging prints `**********`.
3. **Remote URL.** Always `https://github.com/<owner>/<repo>.git`. **Never** `https://x-access-token:<token>@…`.
4. **Supplying the credential.** Git runs as a subprocess with an **argument list and `shell=False`**. The token is passed only through the **environment of that one subprocess** (`EEIP_GIT_TOKEN`), never through arguments and never through the worker's global environment. A static helper script baked into the image (`GIT_ASKPASS=/opt/eeip/bin/git-askpass`) answers git's username prompt with `x-access-token` and its password prompt with `$EEIP_GIT_TOKEN`.
5. **Disabling credential persistence and tracing.** The subprocess environment sets `GIT_TERMINAL_PROMPT=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `HOME=<empty temp dir>`, an empty `credential.helper` (so no helper stores the credential), `core.hooksPath` to an empty directory, `protocol.file.allow=never`, `submodule.recurse=false`, `GIT_LFS_SKIP_SMUDGE=1`; it removes `GIT_TRACE*`, `GIT_CURL_VERBOSE` and similar variables that could print headers. Configuration is passed through `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_n`/`GIT_CONFIG_VALUE_n` environment variables rather than `-c` arguments where values are sensitive [Verify minimum git version for these variables]. None of the configuration values contains the token.
6. **Post-fetch assertion.** After each git command the task checks that `.git/config` does not contain the token string or any `ghs_`-style token pattern and that `remote.origin.url` matches the credential-free form. On failure the workspace is wiped and the job fails with a security alert.
7. **Output handling.** Git stdout/stderr are captured and passed through a redactor (exact token value, `ghs_[A-Za-z0-9]+`, `x-access-token:[^@]+@`, `Authorization:` headers) before any logging or storage. Exceptions raised for failed commands contain only the credential-free argument list, never the environment.
8. **Telemetry.** OpenTelemetry spans record the command name and duration only, never arguments or environment. A global logging filter applies the same redaction to every log record. Celery task results are disabled (`ignore_result`) for sync tasks.
9. **Revocation.** After the job the token is revoked (`DELETE /installation/token`) [Verify]; expiry (about one hour [Verify]) is the backstop.

**Residual risk (accepted):** while git runs, the token is in that subprocess's environment, which the same OS user (or root) can read. This is mitigated by one job per process, a dedicated non-root user, no other software in the worker container, and the isolation in §5.4.3. Alternative considered: `http.extraHeader` via environment-based git config — equivalent exposure, kept as fallback if askpass proves unreliable [Verify].

#### 5.4.2 Temporary workspace and cleanup

| Aspect | Design |
|---|---|
| Location | `${EEIP_WORKSPACE_ROOT}/<job_id>-<random>` created with `mkdtemp`, mode `0700`, owned by the worker user |
| Volume | Dedicated volume mounted `noexec,nosuid,nodev` — nothing in a repository can be executed even by accident; not shared with any other container |
| Lifetime | Exists only during one sync job; parsing and chunking happen in the same job, so file content never leaves the workspace except as redacted rows in Postgres |
| Cleanup | `try/finally` removes the workspace on success, failure or cancellation; removal errors are logged (path only) and left to the sweeper |
| Sweeper | On worker start and at the start of each sync task, workspaces older than the maximum job duration are removed (runs on every sync worker host, since workspaces are local) |
| Limits | Repository size checked from metadata before fetch; volume size quota; file-count and per-file size limits; job wall-clock timeout |
| Crash safety | A killed worker leaves at most one stale workspace, removed by the sweeper on restart |

#### 5.4.3 Worker isolation

| Control | `sync` workers | `embed` / `maintenance` workers |
|---|---|---|
| GitHub App private key | Mounted (read-only secret file; not in environment variables; never passed to git subprocesses) | **Not mounted** |
| Job types | `sync`, `discover` (discovery token is metadata-only) and the `process_webhook` task (uses no GitHub credential) | `embed`; `maintenance` queue (`delete_repository`, scheduled tasks) |
| Repository workspace | Yes (noexec volume) | No |
| OS user | Dedicated non-root | Dedicated non-root |
| Root filesystem | Read-only | Read-only |
| Linux capabilities | All dropped; `no-new-privileges` | Same |
| Docker socket / host mounts | None | None |
| Concurrency | One job per process; separate workspace per job | Low concurrency (model memory) |
| Network egress (production) | GitHub, Postgres, Redis only | Postgres, Redis, embedding provider (if hosted) |
| Executes repository code | **Never** | Never |
| Resource limits | CPU, memory, disk quotas | CPU, memory |

In local development all queues may share one worker container; the controls that matter for credential safety (no token in arguments/URLs/logs, `noexec` workspace, cleanup) apply in development too. Network egress restrictions are applied in production.

#### 5.4.4 Other secrets

| Secret type | Handling |
|---|---|
| Platform secrets (App private key, webhook secret, session pepper, provider API keys) | Docker secrets / env in development; secrets manager in production; never committed; `.env.example` placeholders only; mounted only into the processes that need them. **Exception:** the App private key is a Docker secret file in development and is never provided through environment variables (§5.4.0). |
| Customer secrets found in code | Redacted before storage, embedding and model calls; metadata only |
| Our own repository | Secret scanner as pre-commit hook and in CI |
| Logs | Global redaction filter (`Authorization`, cookies, tokens, key patterns) |
| Rotation | Documented procedure for the App private key (multiple active keys [Verify]) and webhook secret (dual-secret verification window) |

### 5.5 Prompt-injection protection

| Control | Implementation |
|---|---|
| Separation | Retrieved content is delimited data in the context section; never in system instructions; line numbers and IDs added by our code |
| No capabilities | **The MVP model has no tools.** Retrieval scope is fixed by authorization before the call. |
| Output validation | JSON schema; citation validator; only generated GitHub permalinks allowed as links |
| Safe rendering | No raw HTML; no auto-loading external images |
| Untrusted metadata | Commit messages, README text, file names treated as untrusted in UI and prompts |
| Testing | Injection cases in the evaluation set |
| Future tools | Each tool call independently authorized; read-only first; human approval for operational impact |

### 5.6 Audit logging

**Audited actions [MVP]:** login success/failure; logout; session revocation; registration; invitation create/accept/revoke; role changes; project create/delete (including the automatic creator-lead membership, reason `creator` — D30); **project member added/removed; repository assigned/unassigned (with visibility and affected-user count)**; connector install/change/removal; repository select/deselect; repository visibility change; reindex trigger; AI/egress and budget changes; data export; deletion requests; access-review export; reading the audit log. **v1.0:** `access_hold_placed` and `access_hold_released` (only for real readability transitions, §2.8.6); verified GitHub-initiated revocation; webhook compensation (system events). **Operator replay** is recorded in the platform table `operator_audit_events` in the same transaction as the replay (§4.1.2), not in tenant audit events; tenant events written by the replayed processing carry `trigger = 'operator_replay'` and an opaque `operator_action_id`.

**Not audited by default:** individual search queries (kept as messages/usage under retention).

**Record:** actor, action, target, outcome, IP (resolved under the trusted-proxy rule, §2.7.1), user agent, correlation ID, metadata (no secrets, no source content). Append-only for application roles. **[Future]** hash-chaining; SIEM export.

**Audit atomicity (D31 — Approved):**

- **State-changing operations** write their audit event **in the same database transaction** as the change. If the audit insert fails, the whole operation rolls back, so a change can never exist without its audit record, and vice versa.
- **Audited reads** (audit-log reads, data exports, access-review exports) commit their audit event **before** returning data; if the audit write fails, the data is not returned (fail closed).
- **Events without a state change** (failed login, authorization denial) are written in their own transaction.
- **Background jobs** follow the same rule with `actor_type = system` (for example, job state changes and repository revocation).
- **Test:** inject an audit-insert failure and verify that a role change, a repository assignment and a connector removal are not persisted, and that an export returns no data.
- **Operational consequence:** audit-table health is a dependency of every state change (intended); audit capacity and partitioning are therefore operationally important.

### 5.7 Data retention and deletion [MVP]

| Data | Default | Trigger |
|---|---|---|
| Content of revoked/deselected repository | Unreachable from the revocation/deselection commit (immediate for admin actions); for GitHub-initiated signals unreachable from the access-hold commit after queue processing latency (D37, v1.0) and revoked only after verification; hard-deleted by the fenced `delete_repository` job (target within 24 h — Q3); no new content can be written meanwhile (`deletion_pending`) | Disconnect, deselect, verified installation removal, verified repository removal (webhook hint or absence from a complete discovery listing — D36 as amended) |
| Webhook delivery records | Terminal rows only (v1.0, W-6): `processed`/`ignored` short (e.g. 7 days), `failed` longer (e.g. 30 days, for replay); non-terminal rows never deleted; minimal `event_data` only | Retention job |
| Access-hold ledger (v1.0) | Resolved rows after `:ledger_retention` (longer than failed-delivery retention plus the replay window); unresolved rows never deleted | Retention job |
| Operator audit events (v1.0) | Longer than delivery retention | Retention job |
| Usage events | Kept for billing/analytics period, including `unknown_outcome` rows | Retention job |
| Inactive file versions | GC after 7-day grace | Snapshot superseded |
| Conversations and messages | Configurable per org (default proposed 90 days — Q4) | Retention job |
| Audit events | Configurable, longer default | Retention job |
| Usage events | Billing/analytics period | Retention job |
| Organization deletion | Soft delete → purge after grace | Owner request (audited) |

### 5.8 Threat model (STRIDE)

| Category | Threat | Primary controls |
|---|---|---|
| Spoofing | Forged GitHub webhook | HMAC-SHA256 over the raw body with constant-time compare before anything is stored; delivery-ID deduplication; installation → organization resolved by the worker through `installation_routes` (written only by the verified install callback) (§4.1.1) |
| Tampering | Stale worker overwrites newer results or writes content after revocation | Fenced write transactions, fenced completion, `deletion_pending` guards (§2.8.2) |
| Information disclosure | Missed removal webhook leaves de-scoped repository readable | Discovery reconciliation holds repositories absent from a complete listing and revokes them after verification (D36 as amended, v1.0) |
| Information disclosure | Removal webhook lost or abandoned after receipt (v1.0) | Delivery claim generation and lease, sweep, bounded retries, durable compensation that places holds and requests discovery; level-triggered alerts (§4.1.1) |
| Tampering / Denial of service | Stale or out-of-order GitHub event revokes and hard-deletes a repository that was re-added (v1.0) | Webhooks are hints: non-destructive hold, then generation-fenced verification with documented endpoints; observations ordered by start time (§2.8.6) |
| Tampering / Repudiation | Operator replay misuse or spoofed operator identity (v1.0) | Per-person non-inheriting logins; `SET LOCAL ROLE`; transition trigger; same-transaction `operator_audit_events` with `session_user` identity (§4.1.2) |
| Elevation of privilege | Column restrictions silently ineffective because of table-level or default grants (v1.0) | Explicit grants only, allow-list schema guard (PN-1); permissive-policy guard (PN-3a) (§3.1.1, §3.8.7) |
| Spoofing | Install-callback hijack | Single-use `state` bound to session and org; ownership confirmed with GitHub; one installation ↔ one org (UQ) |
| Spoofing | Session theft | httpOnly/Secure cookies; rotation; revocation; sliding expiry |
| Tampering | Writing rows into another tenant | Server-derived org; RLS `WITH CHECK`; composite FKs |
| Tampering | Inconsistent `repository_id` on chunks/embeddings bypassing repository filters | Composite FKs including `repository_id` (§3.8.2) |
| Tampering | Malicious repository content | Treated as data; no execution; `noexec` workspace; parser limits |
| Repudiation | Admin denies granting access | Append-only audit of assignment and membership changes |
| Information disclosure | Cross-tenant or cross-repository retrieval through an application bug | Mandatory application predicate; repository-scoped RLS against omitted filters; composite FKs; leakage suite |
| Information disclosure | Cross-repository disclosure through the dependency graph | Edge-shape constraints; traversal authorization at every step; authorized-only aggregates (§3.8.6) |
| Information disclosure / Elevation | **Compromised API process or arbitrary SQL as `eeip_api`** | **Not prevented by RLS** (attacker controls the context). Parameterized queries only; least-privilege role; network isolation; scanning; audit and anomaly review. Residual risk accepted for MVP; stronger boundaries are [Future] options (§3.8.4) |
| Information disclosure | Over-broad access because GitHub permissions are not mirrored | Admin-only assignment, confirmation, audit, access review (§5.3.2) |
| Information disclosure | Installation token leaked via URL, arguments, logs, config | §5.4.1 mechanism and assertions; credential model with least-privilege token types (§5.4.0) |
| Spoofing / Repudiation | Client spoofs its IP via forwarded headers to evade rate limits or falsify audit | The EEIP-operated ingress overwrites `X-Forwarded-For` with the socket peer and removes `X-Real-IP`/`Forwarded`; Next.js keeps forwarding headers only with a valid ingress marker; FastAPI trusts them only from the Next.js address; FastAPI and Next.js are not directly reachable (§2.7.1, D32 as amended by D32-A1) |
| Spoofing | Workload inside the platform network bypasses the ingress, or forges the ingress marker (v1.1) | Network segmentation (`app` holds only ingress and Next.js); high-entropy marker overwritten by the ingress, never logged or returned to browsers, constant-time comparison, fail-closed when unconfigured; rotation window (§2.7.1) |
| Repudiation | State change committed without its audit record | Audit event in the same transaction (D31) |
| Information disclosure | Authenticated response or stream cached and served to another user | `Cache-Control: private, no-store` (JSON) and `private, no-store, no-transform` (SSE); no caching of authenticated data in Next.js (D19, D32) |
| Information disclosure | Prompt-injection exfiltration | No tools; safe rendering; link validation |
| Information disclosure | Customer secrets sent to external LLM | Redaction; egress off by default |
| Information disclosure | Old answers readable after losing access | §5.3.5 |
| Denial of service | Huge repositories, pathological files | Size/file-count limits; timeouts; queue isolation |
| Denial of service | Query floods; LLM cost runaway | Rate limits; quotas and budgets |
| Elevation of privilege | Member escalates role or self-assigns repositories | Role-matrix tests; admin-only assignment |
| Elevation of privilege | Repository triggers code execution in worker | Never execute; hooks/submodules/LFS disabled; `noexec`; non-root; read-only root FS; dropped capabilities |

**Compliance:** no SOC 2, ISO 27001 or GDPR claims until evidence exists and qualified review has been done.

### 5.9 Backup, restore and disaster recovery — Deferred (v1.0)

**Status:** deferred. Safe for local MVP development, which uses only public or synthetic repositories and no customer data (§13, assumption 7). **Deadline: before any shared, staging or production deployment (M12 at the latest).** Provider-dependent, so it is decided together with Q6.

**Required outcomes:**

- a restore preserves roles, memberships, grants, RLS policies and triggers — D38, D40, PN-1, PN-3a and W-12r depend on them — and a restore test proves it;
- defined recovery-point and recovery-time objectives (§8.5);
- a documented, tested restore procedure (the M12 "backup and restore test");
- backups contain no installation tokens or App private key material (§3.4).

### 5.10 Break-glass access — Deferred (v1.0)

**Status:** deferred. The principle is approved (Q8: no platform-operator access to tenant data by default; audited break-glass only); the mechanism is not yet designed. Safe for local MVP development with no customer data. **Deadline: before any shared, staging or production deployment (M12 at the latest).**

**Required outcomes:**

- an audited, time-limited, per-person mechanism, built on the W-12r operator model (database-authenticated per-person logins, non-inheriting role membership, same-transaction platform audit);
- documented approval and review steps;
- no standing operator access to tenant data.

---

## 6. API design

### 6.1 Conventions

| Concern | Convention |
|---|---|
| Prefix | `/api/v1` |
| Tenant scoping | `/api/v1/orgs/{org_id}/…` (D3 — Approved); membership verified per request; non-members get 404 |
| Pagination | Cursor-based: `?limit=&cursor=` → `{ "items": [...], "next_cursor": … }`; default 25, max 100 |
| Errors | RFC 9457 `application/problem+json` |
| Idempotency | `Idempotency-Key` header on POSTs that create jobs or resources |
| Correlation | `X-Correlation-ID` accepted or generated; echoed; logged; audited |
| Rate limits | Per user and per org; `429` with `Retry-After` |
| Validation | Pydantic; unknown fields rejected on writes |
| Streaming | Server-Sent Events for assistant answers; headers `Content-Type: text/event-stream`, `Cache-Control: private, no-store, no-transform`, `X-Accel-Buffering: no`; keep-alive comment about every 15 s; `stream: false` fallback (§2.7.1, D32) |
| Caching | Authenticated JSON responses carry `Cache-Control: private, no-store` (D19, D32) |
| Client IP | Resolved under the trusted-proxy rule (§2.7.1): set by the EEIP-operated ingress (D32-A1); browser-supplied forwarded headers are never trusted |
| Timestamps | ISO 8601 UTC |
| Versioning | Breaking changes → `/api/v2` |

```json
{
  "type": "https://docs.eeip.example/errors/repository-not-ready",
  "title": "Repository is not ready",
  "status": 409,
  "detail": "Repository acme/payments is still indexing its first snapshot.",
  "code": "repository_not_ready",
  "correlation_id": "01J…",
  "errors": [ { "field": "repository_ids[0]", "message": "not ready" } ]
}
```

### 6.2 Endpoint catalogue

#### Auth and current user

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/auth/register` | none | Create user + session (signup model: D4) |
| POST | `/auth/login` | none | Create session |
| POST | `/auth/logout` | session | Revoke current session |
| POST | `/auth/refresh` | session | Rotate session token |
| POST | `/auth/sessions/revoke-all` | session | Revoke all sessions |
| GET | `/auth/github/start`, `/auth/github/callback` | none | Optional GitHub sign-in |
| GET | `/me` | session | User + memberships + roles |

#### Organizations, members, projects, access

| Method | Path | Min role | Purpose |
|---|---|---|---|
| GET / POST | `/orgs` | any user | List mine / create (caller becomes Owner) |
| GET / PATCH | `/orgs/{org_id}` | member / admin | Details / update |
| DELETE | `/orgs/{org_id}` | owner | Soft delete |
| GET | `/orgs/{org_id}/members` | member | List members |
| PATCH / DELETE | `/orgs/{org_id}/members/{user_id}` | admin | Change role / remove (cascades project access) |
| POST / GET | `/orgs/{org_id}/invitations` | admin | Invite / list |
| DELETE | `/orgs/{org_id}/invitations/{id}` | admin | Revoke |
| POST | `/invitations/{token}/accept` | session | Accept |
| GET | `/orgs/{org_id}/projects` | member | List: only projects the caller belongs to; Owner, Admin and Auditor see all (Auditor: metadata only) — D34 |
| POST | `/orgs/{org_id}/projects` | owner / admin / eng_lead | Create (empty); an Eng Lead creator becomes project lead in the same transaction (D30) |
| GET | `/orgs/{org_id}/projects/{project_id}` | project member (any role) / owner / admin / auditor | Details (metadata only; never repositories or data the caller may not see); everyone else gets 404 — D34 |
| PATCH | `/orgs/{org_id}/projects/{project_id}` | owner / admin / own-project lead (D33) | Update name and description only; no membership or repository fields — D34 |
| DELETE | `/orgs/{org_id}/projects/{project_id}` | **owner / admin** | Delete (audited `project.deleted` with affected-user count; removes members' access) — D34 |
| PUT / DELETE | `/orgs/{org_id}/projects/{project_id}/members/{user_id}` | **owner / admin** (D23 option A; D33) | Project membership (audited) |
| PUT / DELETE | `/orgs/{org_id}/projects/{project_id}/repositories/{repository_id}` | **admin** | Repository assignment (audited; private repos need confirmation) |
| GET | `/orgs/{org_id}/access-review?repository_id=&user_id=&format=json\|csv` | admin / auditor | Who can access what, and why |
| GET / PUT | `/orgs/{org_id}/ai-settings` | admin | Egress consent, providers, budgets |

#### Connectors and webhooks

| Method | Path | Min role | Purpose |
|---|---|---|---|
| POST | `/orgs/{org_id}/connectors/github/install` | admin | Returns `{install_url}` with signed `state` |
| GET | `/connectors/github/callback` | session | Completes installation |
| POST | `/webhooks/github` | HMAC | Verifies signature, records the delivery once (delivery-ID idempotency), enqueues `process_webhook`; 202 fast. Event processing happens in the worker (§4.1.1, D37) |
| GET | `/orgs/{org_id}/connectors` | admin / auditor | Installations, health |
| GET | `/orgs/{org_id}/connectors/{connector_id}` | admin / auditor | Detail |
| POST | `/orgs/{org_id}/connectors/{connector_id}/sync` | admin | Rediscover / reconcile |
| GET | `/orgs/{org_id}/connectors/{connector_id}/sync-runs` | admin / auditor | History |
| DELETE | `/orgs/{org_id}/connectors/{connector_id}` | **owner / admin** | Disconnect: revoke all of the installation's repositories immediately through the management-purpose scope (D38, §3.8.3.1), mark the installation `removed`, schedule deletion — one transaction |

**Webhook events [MVP]:** `installation` (created, deleted, suspend, unsuspend, new_permissions_accepted), `installation_repositories` (added, removed), `push` (default branch), `repository` (renamed, deleted, archived, transferred, visibility changed), `github_app_authorization` (revoked) [Verify].

#### Repositories

| Method | Path | Min role | Purpose |
|---|---|---|---|
| GET | `/orgs/{org_id}/repositories?status=&project_id=&q=&cursor=` | member | Catalog (authorized only; admins also see unselected). **Auditors without repository access receive an empty catalog and 404 on repository detail** (which includes the source-derived technology inventory); repository metadata remains available to them through the access review (§5.3.3) and C1 health views (K1 clarification of D34) |
| GET | `/orgs/{org_id}/repositories/{repository_id}` | repo access | Detail, technology inventory, active snapshot |
| PATCH | `/orgs/{org_id}/repositories/{repository_id}` | admin | Select/deselect, exclusion settings. Deselect runs the deselection transaction (§2.8.2) through the management-purpose scope (D38), synchronously for repositories in any lifecycle state. Select records a durable sync request (D39) and returns **"index requested"**; it returns **409 "deletion in progress"** while `deletion_pending = true` |
| POST | `/orgs/{org_id}/repositories/{repository_id}/index` | admin / lead | Records a durable sync request (D39; idempotent in effect — repeated requests coalesce into one pending sync) and returns **"index requested"**; the API does not create the job. Returns **409** while `deletion_pending = true` or for a disallowed status |
| GET | `/orgs/{org_id}/repositories/{repository_id}/health` | repo access / auditor | Users with repository access: three distinct sync states (D39) — **request pending materialization** (`sync_request_generation > sync_handled_generation`, with request age), **sync job queued / retry_wait / running**, and **last sync succeeded / failed / cancelled** — plus snapshot status, enrichment, errors, freshness. **Auditor without repository access:** organization-level metadata only — repository status fields (including whether a request is pending materialization), indexed commit SHA, last sync time, connector health, sync-run aggregates and path-free error codes/messages; no job-level or snapshot-level detail (C1, D34) |
| GET | `/orgs/{org_id}/repositories/{repository_id}/snapshots` | repo access (owner / admin always) | Snapshot history. Not available to Auditors without repository access (C1, D34) |
| GET | `/orgs/{org_id}/repositories/{repository_id}/tree?path=` | repo access | File tree at indexed SHA |
| GET | `/orgs/{org_id}/repositories/{repository_id}/files/content?path=&start_line=&end_line=` | repo access | Redacted content at indexed SHA |

#### Intelligence

| Method | Path | Min role | Purpose |
|---|---|---|---|
| POST | `/orgs/{org_id}/search` | repo access | Hybrid search |
| POST | `/orgs/{org_id}/assistant/query` | repo access | Grounded Q&A (SSE or JSON) |
| GET | `/orgs/{org_id}/conversations` | own | List |
| GET / DELETE | `/orgs/{org_id}/conversations/{conversation_id}` | own | Detail (withholding per §5.3.5) / delete |
| GET / POST | `/orgs/{org_id}/repositories/{repository_id}/summary` | repo access | Cached / generate |
| GET | `/orgs/{org_id}/repositories/{repository_id}/dependencies?node=&direction=&depth=&edge_types=` | repo access | Graph neighbourhood |
| POST | `/orgs/{org_id}/impact-analysis` | repo access | Impact report |
| GET | `/orgs/{org_id}/impact-analysis/{report_id}` | own / repo access | Stored report |
| GET | `/orgs/{org_id}/risk-indicators?repository_id=&type=` | repo access | MVP subset |
| GET / POST | `/orgs/{org_id}/services`, `/orgs/{org_id}/services/{id}/mappings` | admin / lead | Manual service mapping |

#### Feedback, audit, usage, health

| Method | Path | Min role | Purpose |
|---|---|---|---|
| POST | `/orgs/{org_id}/feedback` | member | Submit |
| GET | `/orgs/{org_id}/feedback?target_type=` | admin | Review |
| GET | `/orgs/{org_id}/audit-events?action=&actor=&from=&to=&cursor=` | admin / auditor | Audit log |
| GET | `/orgs/{org_id}/usage?group_by=feature,model,user&from=&to=` | see matrix | Usage and estimated cost |
| GET | `/healthz`, `/readyz` | none | Liveness / readiness |

### 6.3 Example requests and responses

**POST `/api/v1/auth/login`**

```json
// request
{ "email": "dev@example.com", "password": "••••••••" }
// 200 (session + CSRF cookies set)
{ "user": { "id": "0193…", "email": "dev@example.com", "display_name": "Dev" },
  "memberships": [ { "org_id": "0193…", "org_name": "Acme", "role": "member" } ] }
```

**POST `/api/v1/orgs/{org_id}/connectors/github/install`**

```json
{ "install_url": "https://github.com/apps/<app-slug>/installations/new?state=…",
  "expires_at": "2026-11-22T12:10:00Z",
  "recommendation": "Install on selected repositories only." }
```

**PATCH `/api/v1/orgs/{org_id}/repositories/{repository_id}`**

```json
// request
{ "selected": true,
  "index_settings": { "exclude_globs": ["docs/generated/**"], "max_file_bytes": 1000000 } }
// 200
{ "id": "0193…", "full_name": "acme/payments", "status": "selected",
  "indexed_commit_sha": null, "job": { "id": "0193…", "status": "queued" },
  "visible_to": "owners_and_admins_only" }
```

**PUT `/api/v1/orgs/{org_id}/projects/{project_id}/repositories/{repository_id}`**

```json
// request
{ "confirm_private_access": true }
// 200
{ "project_id": "0193…", "repository_id": "0193…", "repository_visibility": "private",
  "users_gaining_access": 7, "assigned_by": "0193…", "assigned_at": "2026-11-22T10:00:00Z" }
// 422 if repository is private and confirm_private_access is missing/false
```

**GET `/api/v1/orgs/{org_id}/access-review?repository_id=…`**

```json
{ "items": [
  { "repository": { "id": "0193…", "full_name": "acme/payments", "visibility": "private" },
    "users": [
      { "user_id": "0193…", "email": "admin@example.com", "via": "role:admin", "last_login_at": "…" },
      { "user_id": "0193…", "email": "dev@example.com", "via": "project:payments-team", "last_login_at": "…" } ] } ],
  "generated_at": "2026-11-22T10:05:00Z", "next_cursor": null }
```

**GET `/api/v1/orgs/{org_id}/repositories/{repository_id}/health`**

```json
{ "repository_id": "0193…", "status": "ready",
  "active_snapshot": { "id": "0193…", "commit_sha": "9f2c1e…", "published_at": "2026-11-22T10:01:12Z",
                       "graph_status": "complete", "embedding_status": "partial",
                       "embedding_coverage": 0.93 },
  "building_snapshot": null,
  "remote_head_sha": "9f2c1e…", "is_fresh": true,
  "sync_request": { "state": "materialized",                 // or "pending_materialization" (D39)
                    "requested_at": "2026-11-22T09:58:40Z" },
  "sync_job":     { "state": "none" },                       // "queued" | "retry_wait" | "running" | "none"
  "last_sync":    { "state": "succeeded",                    // "succeeded" | "failed" | "cancelled"
                    "finished_at": "2026-11-22T10:01:12Z", "error_code": null },
  "last_run": { "status": "succeeded", "files_changed": 14, "files_excluded": 3,
                "files_fallback_parsed": 1, "chunks_written": 61, "duration_ms": 42100 },
  "last_error": null }
```

`sync_request.state = "materialized"` means a job exists or existed for the request — not that indexing succeeded; success is shown by `last_sync` and the active snapshot.

**POST `/api/v1/orgs/{org_id}/search`**

```jsonc
// request
{ "query": "where do we validate JWT expiry",
  "repository_ids": ["0193…"],          // optional; always intersected with authorized set
  "languages": ["python"], "path_prefix": "services/",
  "mode": "hybrid",                     // lexical | semantic | hybrid
  "limit": 20 }
// 200
{ "mode_used": "hybrid", "degraded": false, "partial_semantic": true, "embedding_coverage": 0.93,
  "results": [ {
    "chunk_id": "0193…",
    "repository": { "id": "0193…", "full_name": "acme/auth" },
    "commit_sha": "9f2c1e…", "file_version_id": "0193…", "blob_sha": "a1b2…",
    "path": "auth/tokens.py", "start_line": 40, "end_line": 72,
    "symbol": "verify_token", "language": "python",
    "snippet": "def verify_token(token: str) -> Claims: …",
    "score": 0.82, "match": { "lexical_rank": 1, "semantic_rank": 3 },
    "permalink": "https://github.com/acme/auth/blob/9f2c1e…/auth/tokens.py#L40-L72" } ],
  "next_cursor": null }
```

**POST `/api/v1/orgs/{org_id}/assistant/query`**

```jsonc
// request
{ "conversation_id": null, "question": "How are refresh tokens rotated?",
  "repository_ids": ["0193…"], "project_id": null, "stream": false }
// 200
{ "conversation_id": "0193…", "message_id": "0193…",
  "status": "answered",                 // answered | insufficient_evidence | refused | degraded
  "answer": [
    { "text": "Refresh tokens are rotated on every use; the previous token is revoked.",
      "citations": [1, 2] } ],
  "citations": [
    { "ordinal": 1, "repository": "acme/auth", "commit_sha": "9f2c1e…", "blob_sha": "c3d4…",
      "path": "auth/refresh.py", "start_line": 12, "end_line": 38,
      "permalink": "https://github.com/acme/auth/blob/9f2c1e…/auth/refresh.py#L12-L38" },
    { "ordinal": 2, "repository": "acme/auth", "commit_sha": "9f2c1e…", "blob_sha": "e5f6…",
      "path": "auth/store.py", "start_line": 88, "end_line": 101, "permalink": "…" } ],
  "searched": { "repositories": 3, "chunks_considered": 50, "embedding_coverage": 1.0 },
  "usage": { "provider": "…", "model": "…", "input_tokens": 0, "output_tokens": 0, "latency_ms": 0 } }

// insufficient evidence
{ "status": "insufficient_evidence", "answer": [], "citations": [],
  "message": "No indexed code in the selected repositories describes token rotation.",
  "searched": { "repositories": 3, "chunks_considered": 50 } }
```

**SSE events** (`stream: true`): `status` → `delta` (provisional text) → `final` (validated answer and citations; replaces provisional text, since unsupported claims are removed) → `error`.

**GET `/api/v1/orgs/{org_id}/conversations/{id}`** — withheld message (§5.3.5):

```json
{ "id": "0193…", "role": "assistant", "status": "withheld",
  "content": null, "citations": [],
  "notice": "This answer cited sources you no longer have access to." }
```

**GET `/api/v1/orgs/{org_id}/repositories/{repository_id}/dependencies?node=file:auth/tokens.py&direction=in&depth=2`**

```json
{ "commit_sha": "9f2c1e…", "graph_status": "complete",
  "nodes": [
    { "id": "0193…", "type": "file", "scope": "repository", "label": "auth/tokens.py" },
    { "id": "0194…", "type": "file", "scope": "repository", "label": "api/middleware.py" },
    { "id": "0195…", "type": "repository", "scope": "repository", "label": "acme/auth" },
    { "id": "0196…", "type": "package", "scope": "organization", "label": "pypi:pyjwt" } ],
  "edges": [
    { "src": "0194…", "dst": "0193…", "type": "IMPORTS",
      "verified": true, "confidence": 1.0, "method": "tree_sitter",
      "evidence": { "path": "api/middleware.py", "start_line": 3, "end_line": 3 } },
    { "src": "0195…", "dst": "0196…", "type": "DEPENDS_ON",
      "verified": true, "confidence": 1.0, "method": "manifest",
      "evidence": { "path": "pyproject.toml", "start_line": 12, "end_line": 12 } } ],
  "truncated": false }
// Organization-scoped package nodes appear only when reached through an authorized edge;
// other repositories that depend on the same package are never listed or counted unless authorized.
```

**POST `/api/v1/orgs/{org_id}/impact-analysis`**

```jsonc
// request
{ "repository_id": "0193…",
  "targets": [ { "path": "auth/tokens.py", "symbol": "verify_token" } ],
  "change_description": "change expiry leeway",   // PR-number input deferred to Release 2 (D29)
  "max_depth": 3, "include_explanation": true }
// 200
{ "report_id": "0193…", "commit_sha": "9f2c1e…", "graph_status": "complete", "warnings": [],
  "changed": [ { "path": "auth/tokens.py", "symbol": "verify_token" } ],
  "dependents": [
    { "path": "api/middleware.py", "depth": 1, "edge": "IMPORTS", "verified": true, "confidence": 1.0,
      "evidence": { "path": "api/middleware.py", "start_line": 3, "end_line": 3 } } ],
  "services": [ { "name": "public-api", "via": "service_mapping" } ],
  "tests": [
    { "path": "tests/test_tokens.py", "basis": "imports", "verified": true },
    { "path": "tests/test_auth_flow.py", "basis": "naming_heuristic", "verified": false } ],
  "owners": [ { "owner": "@acme/auth-team", "source": "CODEOWNERS" } ],
  "recent_history": [ { "sha": "…", "author": "…", "date": "…", "message": "…" } ],
  "explanation": { "status": "answered", "answer": [ ], "citations": [ ] },
  "validation_steps": [ "Run tests/test_tokens.py", "…" ],
  "limitations": "Static analysis cannot detect runtime dependencies (HTTP/RPC, reflection, DI, configuration, message queues)." }
```

**POST `/api/v1/orgs/{org_id}/feedback`**

```json
{ "target_type": "message", "target_id": "0193…", "rating": -1,
  "reason_codes": ["missing_citation"], "comment": "Didn't mention the Redis store." }
```

**GET `/api/v1/orgs/{org_id}/usage?group_by=feature,model&from=2026-11-01&to=2026-11-30`**

```json
{ "from": "2026-11-01", "to": "2026-11-30",
  "groups": [ { "feature": "assistant", "model": "…", "requests": 412,
                "input_tokens": 0, "output_tokens": 0, "estimated_cost": null,
                "price_table_checked_at": null } ],
  "budget": { "monthly_cost_budget": null, "used_fraction": null } }
```

**GET `/api/v1/orgs/{org_id}/audit-events?action=project.repository_assigned`**

```json
{ "items": [ { "id": "0193…", "created_at": "2026-11-22T09:12:00Z",
    "actor": { "type": "user", "id": "0193…", "email": "admin@example.com", "role": "admin" },
    "action": "project.repository_assigned",
    "target": { "type": "repository", "id": "0193…" },
    "outcome": "success",
    "metadata": { "project_id": "0193…", "repository_visibility": "private",
                  "confirm_private_access": true, "users_gaining_access": 7 },
    "ip": "203.0.113.4", "correlation_id": "01J…" } ],
  "next_cursor": null }
```

---

## 7. Development roadmap

Every milestone is a **vertical slice** delivered with tests, lint, type checks, documentation and a report of actual results. Implementation is incremental: **one language end to end first (Python), then each additional language as its own slice.** Infrastructure is added only when a milestone needs it (§2.5).

```mermaid
gantt
  title EEIP MVP plan (indicative, weeks from start)
  dateFormat  X
  axisFormat  %s
  section Foundation
  M1 Scaffold                   :m1, 0, 1
  M2 Identity & tenancy         :m2, after m1, 2
  section Ingestion
  M3 GitHub App, catalog, access :m3, after m2, 1
  M4 Ingestion & snapshots      :m4, after m3, 2
  section Python end to end
  M5 Python parsing & lexical search :m5, after m4, 1
  M6 Embeddings, hybrid, eval   :m6, after m5, 1
  M7 LLM gateway & grounded Q&A :m7, after m6, 2
  M8 Dependency graph (Python)  :m8, after m7, 1
  M9 Impact analysis            :m9, after m8, 1
  section Expansion
  M10a TypeScript/JavaScript    :m10a, after m9, 1
  M10b Go                       :m10b, after m10a, 1
  M10c Java                     :m10c, after m10b, 1
  M11 Summaries & indicators    :m11, after m10c, 1
  section Release
  M12 Hardening & demo          :m12, after m11, 2
  Buffer                        :buf, after m12, 2
```

| # | Milestone | Scope | New infrastructure | Acceptance criteria |
|---|---|---|---|---|
| **M1** (wk 1) | **Scaffold** | Monorepo; Compose with postgres (pgvector), redis (Valkey per P-6), api, worker, web and **ingress (nginx, D32-A1)** on the `edge`/`app`/`internal` networks; ingress marker supplied from the secret store; Next.js proxy file with marker-gated header hygiene; FastAPI skeleton (config, JSON logging, correlation IDs, problem+json, `/healthz`, `/readyz`); OpenTelemetry SDK (no collector); Alembic base migration (extensions, DB roles, UUIDv7 key convention — D20); transaction helper that supports same-transaction audit writes (D31); Celery app with a test task and D14 settings (late ack, ignored results, visibility timeout); Next.js shell with `/api` forwarding per D19/D32; CI (lint, typecheck, tests; PostgreSQL 18.7 / pgvector 0.8.7 primary and PostgreSQL 18 / pgvector 0.8.1 minimum managed-extension baseline per PG-2 as revised 8 Dec 2026); lockfiles pinned to the approved P-6 versions; `TECH_DECISIONS.md`; ADRs from §11 | Six containers (v1.1: ingress added by D32-A1) | `docker compose up` healthy; CI green; Celery round trip; migrations up/down; secret scan clean; **SSE smoke test** (incremental delivery through ingress → Next.js → FastAPI, or `stream: false` fallback recorded); **client-IP tests IP-1 to IP-12** (§2.7.1, D32-A1: resolved IP correct; spoofed forwarding headers and forged markers ignored; marker never reaches FastAPI or the browser and is never logged; FastAPI and Next.js not directly reachable; internal-workload bypass prevented; fail closed when the token is unconfigured; marker rotation) |
| **M2** (wk 2–3) | **Identity and tenancy** | Users, sessions, orgs, members, invitations, projects (empty), project membership, role matrix, org-level RLS with `WITH CHECK`, `eeip_api`/`eeip_worker` roles, audit events, `/me`; UI for login, org switching, members, projects | None | Role-matrix test for every route; RLS tests (cross-org read and write fail); **schema guard test** and RLS context tests (§3.8.7) in CI; session revocation immediate; audit rows for every audited action; **audit atomicity test** (injected audit failure prevents the change — D31); creator-lead, "own projects", per-method project endpoint and Auditor-boundary tests (§5.3.4 — D30, D33, D34); **v1.0:** every tenant table created with explicit grants from the PN-1 inventory (no default privileges, column-level UPDATE) and the allow-list schema guard green; PN-3a policy guard introduced with the first policies |
| **M3** (wk 4) | **GitHub App, catalog, repository access** | App registration docs; install flow with `state` writing `repository_installations` and `installation_routes` in one transaction; webhook endpoint (HMAC, delivery-ID idempotency) and `process_webhook` worker task with routing (§4.1.1, D37); `ingestion_jobs` with the D35 job scope; discovery job using the D14 job protocol with single-transaction fenced completion and discovery reconciliation (D36); selection with `deletion_pending` guard; **admin-only repository assignment with private confirmation; access review endpoint**; disconnect/revoke via the revocation transaction and `delete_repository` job (§2.8.2); connector health UI. **v1.0 (must not move later than M3):** webhook reliability A1 (claim generation and lease, fenced processing, TX-D, sweep, compensation, idempotent effects, replay limits, terminal-only retention, W-7 columns); operator replay A2 (`eeip_operator`, per-person logins, triggers, `operator_audit_events`); routing invariant and `ns_route` protocol A3; access holds, ledger, GitHub verification and S-1 A4 (live API validation of the W-15r classifications first); amended discovery A5; D35-A1 and D14-A2 for `discover`; roles `eeip_lifecycle` and `eeip_operator` (X-9); operator logins provisioned by the interim local/CI procedure (§4.1.2); **OD-4 and DD-1 (initial discovery hand-off, §3.3.4) decided before M3 starts** | `beat` (delivery sweep only; §2.5) | Signature and replay tests (invalid signature stores nothing; replayed delivery processed once); unknown installation → `unrouted`, retried, then `ignored`, no tenant data touched; foreign `installation_id` rejected; D35 scope and index tests (§3.8.7); default-deny and assignment tests (§5.3.4); admin disconnect makes the repository unreachable in the same request; **D38 management-scope tests (§5.3.4) pass, including the C2–C4 and C7 runtime checks on the selected PostgreSQL version**; selection and reindex record durable sync requests (D39) and the health view shows "request pending materialization"; including revocation/deselection in all five lifecycle states, role and cross-organization rejections, fail-closed context, no content or job-detail access, and unaffected `eeip_api` content scope; schema guard checks for `eeip_lifecycle` (§3.8.7); GitHub-initiated revocation unreachable once `process_webhook` commits the access hold (latency measured); partial or failed discovery listing holds and revokes nothing; **v1.0:** A1 delivery tests (§4.1.1), A2 operator tests (§4.1.2), FK and RT tests (§3.3.4), H and V tests (§2.8.6), claim tests C-1 to C-7 for `discover` (§2.8.1), PN-1 and PN-3a guards, RL-5 classes for the admin and webhook revocation paths (§5.3.7); observed-at guard tests incl. `metadata_observed_at IS NULL`; re-select returns 409 while deletion is pending; discovery uses a metadata-only token that cannot fetch content (§5.4.0); Auditor catalog empty and repository detail 404 (K1); Auditor health view shows only organization-level, path-free metadata (C1) |
| **M4** (wk 5–6) | **Ingestion and snapshots** | Token minting and **askpass git integration (§5.4.1)**; `noexec` workspace, cleanup and sweeper; exclusions; secret redaction; `index_snapshots`, `file_versions`, commits; incremental diff; tree verification; atomic publish; generation-fenced job protocol with `clock_timestamp()` lease checks and expiry-checked heartbeats (§2.8.1), fenced write transactions with transaction and lock timeouts (§2.8.2), coalescing, retries, rate limits; reconciliation; in-job sync-token refresh (§5.4.0); GC with `last_touched_at`; two-phase provider usage accounting; progress UI. Parsing is a stub (line chunking) at this stage. **Follow-up:** commit-history consistency — tag `commits` with the snapshot that introduced them and filter history on published snapshots (§8.1). | No new container: `beat` (from M3) gains the D40 reconciliation schedules; roles `eeip_scheduler`, `eeip_maintenance` (X-9) | No duplicates on retry; killed worker recovers; all D14 concurrency tests in §2.8.1 pass (including lease expiry during lock wait and the expired-heartbeat revival test); D39 materialization, completion hint and follow-up sync with the D39 tests (§2.8.3); D40 reconcilers R1–R4 and **R8** (v1.0) with `eeip_scheduler`/`eeip_maintenance`, frozen candidate-list cycles and the D40 tests (§2.8.4); D14-A2 claim and reclaim tests for `sync` (C-1 to C-7, §2.8.1); installation cleanup and hold-ledger retention tasks; T2−T0 latency baseline per RL-1 path and threshold proposal (no threshold before measurement); OD-7 values set; G1 job messages `(organization_id, job_id)` with forged-message tests; all lifecycle race tests in §2.8.3 pass (stale writes, revocation during sync, deselect/re-select, discovery during deletion, GC vs reuse, usage accounting); `process_webhook` revocation latency measured; incremental sync processes only changed files; planted secrets never stored; **token never appears in `.git/config`, process arguments (checked via process listing in test), logs or DB**; workspace removed on success, failure and crash; tested on ≥ 3 real public repositories |
| **M5** (wk 7) | **Python parsing and lexical search** | Tree-sitter Python; symbols; chunker; `file_imports` extraction (Python); code-aware full-text; trigram; repository-scoped RLS (D21) on content tables with plan check; search API/UI; file browser | None | Search works **with no AI provider**; chunk line ranges verified against source for Python fixtures; leakage suite covers search and file endpoints; RLS performance measured; **v1.0:** every content query uses the `readable_repositories` helper (static check) and RL-5 classes A, B, C and H pass for search and file endpoints (§5.3.7) |
| **M6** (wk 8) | **Embeddings, hybrid search, evaluation harness** | `EmbeddingProvider` with in-process and fake implementations (hosted adapter only if the benchmark needs it); `chunk_embeddings`, HNSW; RRF; pending-embedding behaviour; golden set v1 on Python repositories; Recall@K, MRR, nDCG | None (model in-process; weights volume) | Hybrid vs lexical comparison reported; recall under permission filters measured; embeddings-down fallback; `embedding_coverage` correct during incremental syncs |
| **M7** (wk 9–10) | **LLM gateway and grounded Q&A** | Provider adapters (one hosted + Ollama), egress gate, budgets, usage events, prompts, structured output, citation validator, abstention, SSE, conversations, withholding rule (D26), feedback UI | None (Ollama optional, on host) | Every answered claim validly cited or `insufficient_evidence`; injection suite passes; budget refusal; provider outage → degraded; citations resolve to exact commit and blob; **v1.0:** readability re-check before `final` and during generation, RL-5 stream classes S1–S3 pass, Δ_sse measured (§5.3.7) |
| **M8** (wk 11) | **Dependency graph (Python)** | Python import resolver; `pyproject.toml`/`requirements*.txt`; CODEOWNERS; git-history edges; graph resolution in publish gate; service mapping; graph API/UI | None | Provenance and `is_verified` on every edge; edge-shape and file-derived CHECK constraints enforced (cross-repository edge insert fails); edges switch atomically with snapshots; resolver accuracy measured on Python fixtures; graph leakage tests |
| **M9** (wk 12) | **Impact analysis** | Traversal, tests, owners, history, LLM explanation, limitations, `graph_status` warnings; inputs are files/symbols and change description (PR-number input deferred to Release 2 — D29) | None | Deterministic report without LLM; known-answer fixtures pass |
| **M10a–c** (wk 13–15) | **Language expansion, one per slice** | Each slice adds one language: grammar, chunking rules, symbol extraction, import resolver, manifest parser, fixtures, evaluation questions. Order: TypeScript/JavaScript → Go → Java. | None | Each language meets the same line-range, resolver-accuracy and retrieval checks as Python before the next starts |
| **M11** (wk 16) | **Summaries and indicator subset** | Cached repository summaries; MVP indicators | None | Indicators show definition and evidence, labelled heuristic; summaries cited and validated |
| **M12** (wk 17–18) | **Hardening and demo** | Full evaluation (3–5 repositories in different languages, 50–100 questions); p50/p95; cost per query; backup and restore test; deletion verification; dependency and container scanning; UX polish | OTel Collector only if dashboards are needed | All spec release gates pass with an evidence report; **v1.0:** before any shared deployment — backup/restore/DR (§5.9) and break-glass (§5.10) required outcomes met, Q6 provider chosen and provider-dependent checks done (§9) |
| Buffer (wk 19–20) | — | Feedback, fixes | — | — |

Total ≈ 18 weeks plus buffer, against the spec's 10–14. The increase comes from doing languages one at a time and from the hardening added in this revision. **First cut candidates if time is short:** M10c (Java), then M11.

**Spec release gates mapped to milestones:**

| Release gate (spec §10) | Verified in |
|---|---|
| No cross-tenant / cross-repository leakage | M2, M3, M5, M7, M8, M12 |
| Code claims cited or explicit insufficient evidence | M7, M12 |
| Retries do not create duplicate chunks | M4, M5 |
| Revoked/deleted repositories inaccessible; deletion policy followed | M3, M4, M12 |
| Model/provider failures degrade gracefully | M6, M7 |

**Definition of done for every milestone:** code + migrations; unit and integration tests; lint, format and type checks run; docs updated; report listing files changed, **actual** test results and known limitations.

---

## 8. Risks and improvements

### 8.1 Technical risks

| Risk | Likelihood / impact | Mitigation |
|---|---|---|
| Postgres full-text quality on code identifiers | High / High | Identifier splitting, trigram, weighting; benchmark in M5 |
| Filtered HNSW recall loss | Medium / High | Iterative scans [Verify] or exact scan; measured in M6 |
| Repository-scoped RLS degrades query plans | Medium / Medium | Measured in M5/M6; documented fallback (§3.8.3) |
| Over-broad access from EEIP-managed permissions | Medium / High | §5.3.2 controls; access review; audit |
| Token leakage through git tooling | Low / High | §5.4.1 mechanism, assertions and tests |
| Import-resolution accuracy | High / Medium | Confidence levels, unresolved nodes, per-language fixtures |
| In-process embedding memory/CPU on developer machines | Medium / Medium | Low `embed` concurrency; small model for development; fake provider in CI; HTTP server option later |
| Secret-scanner false negatives | Medium / High | Rules + entropy; credential files excluded; egress off by default |
| Celery + Redis with long tasks | Medium / Medium | Postgres job/snapshot tables as truth; idempotent upserts; leases; reconciliation |
| Local development needs a public webhook URL | High / Low | Webhook-forwarding tool; reconciliation works without webhooks |
| LLM cost runaway | Medium / Medium | Hard budgets; cached summaries |
| Large monorepos | Medium / Medium | Limits; path exclusions; incremental after first index |
| Scope vs solo capacity | High / High | Milestone gates; cut M10c then M11 |
| Redis licensing | Low / Medium | Verify; Valkey drop-in |
| Tree-sitter binding API changes | Medium / Low | Pin; thin adapter |
| GitHub-initiated revocation delayed behind long jobs on the `sync` queue | Medium / Medium | `process_webhook` is short; latency measured in M4; a dedicated queue would be a separate decision (D24 unchanged) |
| Management-scope role misconfiguration (inheriting membership; policies applying to `eeip_api`; extra grants on `eeip_lifecycle`) | Low / High | Non-inheriting membership; schema guard (§3.8.7); D38 tests including "`eeip_api` content scope unaffected"; PostgreSQL behaviour verified in §9 before M3 |
| Admin revocation blocked by long worker transactions | Low / Low | Fenced writes are short (§2.8.2); revocation uses a bounded `lock_timeout`; on timeout the whole transaction rolls back and the API returns a retryable error |
| Reconciler backlog / long cycles (D40) | Medium / Medium | Bounded cycles (`ceil(item_count/batch)+1`); metrics and alerts on cycle duration, items per cycle and outstanding candidates; batch size and *K* tunable |
| Broker compromise (G1) | Low / Medium | Messages carry identifiers only and are re-validated under organization RLS; impact limited to denial of service or redundant idempotent work; Redis isolated and authenticated |
| D38 depends on PostgreSQL ≥ 16 role semantics | Medium / High | PostgreSQL 18 selected (P-4, 8 Dec 2026); role options runtime-checked locally on 16–19 (P-7) and on 18 with pgvector 0.8.1–0.8.7; C2 makes the design safe if policy applicability differs; C7 runtime checks gate M3; provider admin-role behaviour checked with Q6 (§9.7) |
| Sync request not materialized (worker or queue outage) | Low / Medium | Request durable in PostgreSQL; R4 recovery; health shows "request pending materialization"; age alert |
| Timeout tuning for fenced writes and heartbeats | Medium / Medium | Ratios fixed (heartbeat ≤ lease/3; write transaction ≪ heartbeat interval); values tuned in M4; race tests in §2.8.3 |
| Commit history visible ahead of the published snapshot | Medium / Low | Consistency, not security. **M4 follow-up:** tag `commits` with the snapshot that introduced them and filter history on published snapshots |
| Discovery listing not an atomic snapshot | Medium / Low | v1.0: absence is only a candidate — hold plus repository-level verification before any revocation; presence is authoritative; observed-at guard; complete-listing requirement |
| Access holds keep repositories unreadable during a GitHub outage or suspension (v1.0) | Medium / Medium | Intended fail-closed, non-destructive behaviour (S-1); verification retries, compensation, R8; hold-age alert |
| GitHub token-mint and endpoint semantics differ from the W-15r classification (v1.0) | Medium / High | Live API validation before M3 (§9); any unclassified response is `UNKNOWN`, which never revokes |
| Webhook delivery lost or abandoned after receipt (v1.0) | Low / High | Claim generation and lease, sweep, bounded retries, durable compensation, level-triggered alerts (§4.1.1) |
| Column privilege restrictions bypassed by table-level or default grants (v1.0) | Medium / High | PN-1 explicit grants and allow-list schema guard from M2 |
| Duplicate provider calls by stale workers | Low / Low | Bounded by batch size; always accounted for (`provider_call_id`) |
| Audit-table or usage-table health blocking operations | Low / Medium | Intended (D31, B4); capacity and partitioning monitored |

### 8.2 Architectural weaknesses (accepted for MVP)

- **Single active snapshot:** no per-branch or historical queries. The blob-keyed design extends to multiple snapshots later.
- **Single Postgres for OLTP, search and vectors:** shared failure and contention domain. Queue isolation now; replicas or Qdrant later.
- **Static analysis only:** runtime dependencies missed; stated in every report.
- **EEIP-managed permissions:** can diverge from GitHub (§5.3.2).
- **Graph resolution in the publish gate:** large repositories take longer to publish. Can be moved to its own stage later if measurements require.
- **GitHub-initiated revocation is asynchronous:** reads are blocked when the access hold commits after `process_webhook` queue latency, and revocation follows verification (D37 as amended in v1.0); admin-initiated disconnect is immediate.
- **Project assignments of revoked repositories persist:** if a revoked repository returns and is re-selected, earlier project members regain access without a new assignment. The behaviour of assignments after revocation is **deferred decision OD-4**, which must be decided **before M3** (§12.3); v1.0 does not change it.

### 8.3 Complexity removed or deferred

| Item | Status in v0.2 |
|---|---|
| Separate `parse` and `graph` queues | Removed; three queues |
| Encrypted Redis cache for installation tokens | Removed; mint per job |
| Separate HTTP embedding service in development | Removed; in-process provider (HTTP option kept for later) |
| Compose profiles for observability, local LLM, embeddings | Removed from M1; added only when a milestone needs them |
| `packages/ui` | Deferred |
| Separate `services/api` and `services/worker` codebases | One backend project (D1, Approved) |
| DB-configurable roles | Fixed roles in code (D12, Approved) |
| Polymorphic `graph_nodes.ref_id` | Removed (unenforceable) |
| S3, Neo4j, Temporal, Kubernetes | Deferred |
| LLM question classification | Rules first |

### 8.4 Inconsistencies in PROJECT_SPEC.md

1. §4.7 lists nine indicators as MVP requirements, but §3 places risk intelligence in Release 3 and the definition of done omits them. → Deterministic subset (D9).
2. §4.5 lists `Commit` and `Pull Request` nodes, but PR ingestion is "later". → Commits via git; PR-number input to impact analysis deferred to Release 2 (D29 — a recorded deviation from spec §4.6).
3. §8 flat API routes vs "never trust client-supplied organization IDs". → Org-scoped paths (D3).
4. Role semantics undefined. → Matrix in §5.2.
5. §7 uniqueness example would duplicate unchanged files per commit. → Blob-keyed file versions (D13).

### 8.5 Missing requirements to add to the spec

- Non-functional targets (latency, maximum repository size, freshness, availability, RPO/RTO).
- Signup model and email delivery.
- Retention defaults; tenant offboarding/export; user account deletion.
- Platform-operator access policy (break-glass).
- **Customer offboarding guidance** given EEIP-managed permissions (remove users in EEIP when removed from GitHub).
- Supported languages and their order (now: Python first).
- Default data-egress stance.
- Monorepo handling.
- Environments and future hosting target.
- Accessibility and browser support.
- Billing (out of MVP; usage events designed to feed it).
- Commit history depth.

### 8.6 Possible improvements

- Evaluation harness from M6 so later milestones are measured.
- "Why this result" explanation in search.
- Retrieval traces for debugging without storing prompts.
- Service catalog accepting `catalog-info`-style files later.

---

## 9. Technology validation

**Apart from the §9.1 tier, nothing in this section is runtime-verified.** **v1.1 note:** the §9.1 tier was executed under P-7 (26–27 Nov 2026); its runtime results, exact versions and evidence are recorded in `docs/TECH_DECISIONS.md`, which supersedes the §9.1 status column below. All other tiers are unchanged. Validation is split by the milestone that first depends on it (X-1, v1.0); each tier must pass before that milestone starts. **Status** (X-7): **Documentation-checked** — compared with current official documentation only; **Not checked** — not yet compared. Runtime results, selected versions and check dates are recorded in `docs/TECH_DECISIONS.md`. Running the pre-M1 tier requires authorization **P-7** (pending, §12.4); approving the architecture does not authorize it.

**PostgreSQL version selection (OD-1 criteria — Approved in principle; recorded in v1.0).** Requirements: **≥ 16** (D38 C1: `WITH INHERIT` / `WITH SET` grant options); pgvector support for HNSW, half-precision vectors and iterative index scans; availability on the candidate managed providers (shortlist only after Q6); at least one minor release available. *(Recorded in v1.0: "No version is selected"; PostgreSQL 19, released 19 Nov 2026, was not assumed suitable.)* **Decided 8 Dec 2026 (P-4): PostgreSQL 18** — it meets every criterion on the verified managed providers, with pgvector 0.8.1 or later. 19 was rejected: no minor release yet, preview only on AWS RDS and Azure. Evidence E13 and the justification are in `docs/TECH_DECISIONS.md` §1.7. Local development uses PostgreSQL 18.7 with pgvector 0.8.7 (**P-5**, final). CI tests 18.7 / 0.8.7 as primary and PostgreSQL 18 with pgvector 0.8.1 as the minimum managed-extension baseline (**PG-2**, revised 8 Dec 2026; the former 16.16 floor is superseded and PostgreSQL 16 compatibility is not required). Version pins (**P-6**) are approved. **Q6:** hosting model approved — managed PostgreSQL; the concrete provider and region stay deferred to the shared-deployment stage and must offer PostgreSQL 18 with pgvector ≥ 0.8.1 (§9.7).

### 9.1 Before M1

| Area | What to verify | Status |
|---|---|---|
| Runtimes | Supported Python and Node.js LTS versions; compatibility with all libraries | Not checked |
| Python tooling | `uv` lockfiles and optional dependency groups; Ruff; mypy or pyright; pytest + pytest-asyncio; testcontainers-python | Not checked |
| Backend | FastAPI, Pydantic v2; SQLAlchemy 2.x async with asyncpg vs psycopg 3 (incl. after-commit hooks with async sessions, for D14 enqueue-after-commit); Alembic; Celery and Redis-broker caveats (visibility timeout, `acks_late`, `ignore_result`); redis-py; PyJWT (RS256 App JWT); HTTPX (redirect following can be disabled per request — W-15r); Uvicorn/FastAPI trusted-proxy configuration (D32); UUIDv7 source for the chosen Python version — standard library or pinned library (D20) | Not checked |
| PostgreSQL — local candidate | A locally runnable PostgreSQL ≥ 16 meeting the OD-1 criteria; pgvector Docker image; `vector`, `pg_trgm`, `citext` extensions; HNSW, half-precision vectors and iterative index scans available in the image; native UUIDv7 availability (D20 database default only if available) | Not checked |
| Redis — G1 | Authentication (ACL / `requirepass`), TLS support in the local deployment, network isolation; Redis licence vs Valkey drop-in | Not checked |
| Frontend | Next.js and App Router conventions; React; Tailwind major version; shadcn/ui compatibility; TanStack Query; OpenAPI → TypeScript generator; pnpm; Vitest, Playwright; **D19/D32:** how `/api` forwarding passes cookies and CSRF headers, whether it sets or overwrites `X-Forwarded-For`/`X-Real-IP`/`Forwarded` (and middleware header normalization if not), whether SSE streams without buffering, and caching defaults for the chosen version **in a production build** (RL-4) | Not checked |
| Observability | OpenTelemetry Python instrumentation for FastAPI, Celery, SQLAlchemy, HTTPX; exporter configuration without a collector | Not checked |
| Infrastructure | Docker Compose spec; GitHub Actions runners. (Container hardening is validated before M4 and is not an M1 blocker.) | Not checked |
| Ingress — client IP (D32-A1, v1.1) | nginx overwrites `X-Forwarded-For` with `$remote_addr`, removes `X-Real-IP`/`Forwarded`, injects the marker from an environment template and hides it from responses, streams SSE unbuffered; Next.js proxy file keeps forwarding headers only with a valid marker (constant-time compare, fail closed); Uvicorn trusts only the Next.js address; network isolation | Runtime-verified in the pre-M1 spike (tests IP-1 to IP-9, IP-11, IP-12 — `docs/TECH_DECISIONS.md`) |

### 9.2 Before M2

| Area | What to verify | Status |
|---|---|---|
| PostgreSQL — RLS basics | Behaviour of unset `current_setting(…, true)` and of `string_to_array` on empty/NULL values in policies; `FORCE ROW LEVEL SECURITY` and `WITH CHECK`; whether a `FOR ALL` restrictive policy without `WITH CHECK` applies its `USING` expression to inserts and updates (basis for D37); `SET LOCAL` / `set_config(…, true)` through the chosen pooler | Not checked |
| PostgreSQL — integrity | Composite FKs that include non-key columns (matching unique constraints); `DEFERRABLE` composite FKs | Not checked |
| PostgreSQL — privileges (PN-1, PN-3a) | Introspection of `information_schema.role_table_grants`, `role_column_grants` and `pg_default_acl` for the allow-list test; `pg_policies` (`permissive`, `roles`, `qual`, `with_check`) and `pg_auth_members` for the policy guard; column-level UPDATE plus row-lock (`FOR UPDATE`/`FOR SHARE`) privilege requirements | Not checked |
| Security libraries | argon2-cffi parameters (Argon2id, D4) | Not checked |
| Email | Provider terms and selection (Q5 / OD-8) | Not checked |

### 9.3 Before M3

| Area | What to verify | Status |
|---|---|---|
| PostgreSQL — D38 management role | Grant options and defaults; `SET ROLE` session-user SET check; `SET LOCAL` / `RESET ROLE` / savepoint semantics; permissive/restrictive combination; `PUBLIC` policies; SELECT policies on `UPDATE … WHERE`; UPDATE/INSERT column-privilege rules; `ON CONFLICT DO NOTHING` without target needs no SELECT; RI checks bypass RLS; `SECURITY INVOKER` default (§3.8.3.1) | **Documentation-checked** (v0.9, current docs); re-check on the selected version |
| PostgreSQL — D38 runtime checks (C7) | Policy applicability to a non-inheriting member (mitigated by C2); `repo_scope_api` not applying after `SET LOCAL ROLE`; partial unique index as arbiter for `ON CONFLICT DO NOTHING` without a conflict target (also D35-A1); `current_user` inside the trigger after `SET LOCAL ROLE` | Not checked (runtime) |
| PostgreSQL — D14 time and locking | Semantics of `now()`, `statement_timestamp()` and `clock_timestamp()`; `lock_timeout`, `statement_timeout` and `idle_in_transaction_session_timeout` (per transaction / per role); re-evaluation of blocked `UPDATE … WHERE` and `SELECT … FOR UPDATE` under `READ COMMITTED`; conflicts between `FOR SHARE` and `FOR NO KEY UPDATE`; partial unique indexes; `FOR UPDATE` lock ordering; `INSERT … ON CONFLICT … DO UPDATE … WHERE` (discovery guards) | Not checked |
| PostgreSQL — v1.0 amendments | Unique-violation SQLSTATE `23505` and `diag.constraint_name` through the chosen driver; full rollback of a single-statement claim transaction (D35-A1, D14-A2); `FOR UPDATE SKIP LOCKED` under `READ COMMITTED` (TX-B, TX-E, TX-H); deferred `NO ACTION` FK combined with an immediate `ON DELETE CASCADE` in one statement, and that the cascade into a global table needs no grant to the deleting role (W-13r); `hashtextextended` stability on one server and shared/exclusive transaction advisory locks through the pooler (W-13c); `xid8` column default `pg_current_xact_id()` and `pg_visible_in_snapshot` (W-12r trigger, RL-5 oracle); protection of `session_replication_role` from application roles; `GRANT … WITH INHERIT FALSE, SET TRUE` for per-person logins created by a broker | Not checked |
| GitHub | App permission names (Metadata: read, Contents: read); **installation token request with `repository_ids` and `permissions` scoping**; token lifetime; **token revocation endpoint**; `x-access-token` username convention; webhook events and payloads (incl. visibility changes); rate limits and secondary limits; multiple App private keys; webhook forwarding for local development; **D25:** App JWT maximum lifetime and clock-skew allowance; permission required by the list-installation-repositories endpoint and its behaviour with a metadata-only discovery token; token-creation rate limits; **D36:** pagination semantics of the installation-repositories listing (non-atomic; total-count fields for completeness checks); **D37:** webhook payload fields needed for `event_data`, delivery-ID header guarantees, installation event types (created, deleted, suspend, unsuspend), whether a reinstall issues a new installation ID, webhook-secret rotation | Not checked |
| GitHub — W-15r live API validation | Token-mint status codes: 422 for a repository not accessible to the installation, 403 for a suspended installation, 404 for a deleted installation; presence of the `repositories` field (ID and `full_name`) in the access-token response; `GET /repos/{owner}/{repo}` 301 behaviour on rename/transfer; `GET /app/installations/{id}` 404 and `suspended_at`; redelivery reusing `X-GitHub-Delivery`; no automatic redelivery after a 2xx; propagation delay after removal (to size `Δ_confirm`) | Not checked (live validation required) |

### 9.4 Before M4

| Area | What to verify | Status |
|---|---|---|
| PostgreSQL — D40 reconcilers | Two-key vs single-`bigint` advisory-lock key spaces (non-overlapping); `pg_try_advisory_xact_lock` release at commit and pooler behaviour; single-statement snapshot semantics for `INSERT … SELECT` (frozen candidate list); data-modifying `WITH … RETURNING` counted in the main `UPDATE` (exact `item_count`) and the SELECT privilege needed for `RETURNING 1`; `READ COMMITTED` per-statement snapshots and `SELECT … FOR UPDATE` returning the latest committed row version, with a runtime interleaving test; permissive `FOR SELECT` policies `TO` a role combined with `org_isolation`; inventory of advisory-lock use by third-party libraries | Partly documentation-checked (data-modifying `WITH … RETURNING`); otherwise not checked |
| Git | Minimum git version in the worker image for `GIT_CONFIG_COUNT`/`KEY`/`VALUE` variables; `GIT_ASKPASS` behaviour with HTTPS and `GIT_TERMINAL_PROMPT=0`; blobless partial clone and `ls-tree` behaviour; `protocol.file.allow`; LFS skip-smudge variable | Not checked |
| Infrastructure | Container hardening options (read-only root FS, `noexec` volumes, dropped capabilities) on Docker Desktop for Windows and Linux | Not checked |
| Secret scanning | Candidates (e.g. gitleaks, detect-secrets, TruffleHog): licence, embeddability, coverage, maintenance | Not checked |
| Latency measurement | Test set-up for RL-1 timestamps and the T2−T0 baseline per path (§5.3.7) | Not checked |

### 9.5 Before M5 / M6

| Area | What to verify | Status |
|---|---|---|
| Parsing | `tree-sitter` Python binding version and API; Python grammar packaging first, then TS/JS, Go, Java; licences; wheel availability | Not checked |
| PostgreSQL — search and vectors | RLS restrictive policies and their effect on GIN/HNSW plans (D21, M5/M6); pgvector HNSW filtering, half-precision vectors and iterative index scans on the selected version; `ON DELETE SET NULL (column)` form | Not checked |
| Embeddings | In-process library (e.g. a sentence-embedding library) with CPU-only installation size; candidate code-capable models: licence (commercial use), dimensions, context length, CPU throughput; hosted providers' retention terms (OD-3) | Not checked |
| Reranking | In-process cross-encoder licences and CPU latency | Not checked |

### 9.6 Later milestones

| Area | What to verify | Status |
|---|---|---|
| LLM providers — GroqCloud (D8), M7 | Official Groq Python SDK version and API compatibility (and whether an OpenAI-compatible endpoint is used instead); current model catalogue, context windows and deprecation schedule; **structured output** support per model (JSON schema / JSON mode / tool calling) and its reliability for the claims-with-citations schema; **streaming** behaviour and how errors surface mid-stream; **usage reporting** (input/output tokens, availability in streamed responses, request IDs); rate limits and quotas for the development plan; **data retention, logging and training-use policies** for API inputs and outputs, and any zero-retention option; region/data-residency statements; terms for sending repository content. Record the date checked. | Not checked |
| LLM providers — Ollama, M7 | Local API version; structured output and streaming support for the chosen local model; model licence | Not checked |
| PostgreSQL — graph, M8 | `NULLS NOT DISTINCT` unique constraints (graph edges only; nodes use a non-null `scope_key`) | Not checked |
| Pricing | **No prices in code.** Stored in `provider_price_tables` with `source_url` and `checked_at` | — |

### 9.7 Provider-dependent (after Q6; before any shared deployment)

| Area | What to verify | Status |
|---|---|---|
| Managed PostgreSQL | Offered major versions and minor cadence; major-upgrade path; pgvector version and upgrade path; `pg_trgm`/`citext` on the allow-list; role model without a superuser (role creation, `GRANT … WITH INHERIT FALSE, SET TRUE` from the provider's admin role, PostgreSQL 16 CREATEROLE rules); restore preserves roles, memberships, grants, policies and triggers (§5.9); provider-managed pooler behaviour (`SET LOCAL`, `SET LOCAL ROLE`, `RESET ROLE` / `DISCARD ALL`, transaction advisory locks, prepared statements); control of `statement_timeout`, `lock_timeout`, `idle_in_transaction_session_timeout` and any forced `default_transaction_isolation`; connection limits and TLS; `pg_stat_statements`; data residency | Not checked |
| Managed Redis / Valkey | ACLs; `noeviction` for the broker; TLS | Not checked |
| Operator credentials | Credential broker for per-person short-lived database logins (W-12r, §5.10) | Not checked |

---

## 10. Initial project structure

```text
enterprise-engineering-intelligence/
├── apps/
│   └── web/                              # Next.js (App Router, TypeScript)
│       ├── src/app/                      # (auth)/, (app)/orgs/[orgId]/{repos,search,assistant,graph,impact,settings,access,audit,usage}
│       ├── src/components/               # shadcn/ui + app components
│       ├── src/features/                 # feature-scoped hooks and components
│       ├── src/lib/                      # API client wrapper, auth helpers, utilities
│       ├── tests/
│       └── package.json
├── services/
│   └── backend/                          # ONE Python project → two entrypoints (api, worker)  [D1]
│       ├── pyproject.toml                # optional group "local-embeddings" (worker image; also API image when in-process query embedding is configured — Q9)
│       ├── uv.lock
│       ├── alembic/                      # migrations, RLS policies, DB roles
│       ├── bin/git-askpass               # static credential helper (§5.4.1)
│       ├── src/eeip/
│       │   ├── main.py                   # FastAPI app factory
│       │   ├── worker.py                 # Celery app (+ beat schedule: delivery sweep from M3, D40 schedules from M4)
│       │   ├── core/                     # config, logging + redaction, telemetry, errors, secrets
│       │   ├── db/                       # engine, session, RLS context (SET LOCAL), base models
│       │   ├── api/v1/                   # router aggregation, dependencies (session, org context)
│       │   └── modules/
│       │       ├── identity/
│       │       ├── tenancy/              # orgs, members, invitations, projects
│       │       ├── authz/                # role matrix, authorized_repository_ids, access review
│       │       ├── audit/
│       │       ├── connectors/github/    # App JWT, token minting, webhooks, API client
│       │       ├── ingestion/            # git runner, workspace, diff, exclusions, snapshots, publish
│       │       ├── security_scan/
│       │       ├── parsing/              # language registry; python first, others added per slice
│       │       ├── indexing/             # chunking, embedding jobs
│       │       ├── search/
│       │       ├── llm/                  # gateway, LLM + embedding providers (in-process, fake, hosted, http)
│       │       ├── assistant/
│       │       ├── graph/                # resolvers per language, traversal
│       │       ├── impact/
│       │       ├── indicators/
│       │       ├── feedback/
│       │       └── usage/
│       └── tests/
│           ├── unit/
│           └── integration/
├── packages/
│   └── api-client/                       # TypeScript client generated from OpenAPI
├── infrastructure/
│   ├── docker/                           # backend Dockerfile (targets: api | worker), postgres init SQL
│   ├── ingress/                          # v1.1 (D32-A1): nginx config template; marker injected from the secret store, never committed
│   ├── scripts/                          # bootstrap, seed, OpenAPI generation, DB reset
│   └── deployment/                       # placeholder (later)
├── tests/
│   ├── integration/                      # cross-component flows
│   ├── security/                         # isolation, authz matrix, schema guard, token leakage, injection
│   └── evaluation/                       # datasets, golden answers, runners, reports
├── docs/
│   ├── INITIAL_ARCHITECTURE.md           # this document
│   ├── PRD.md  ARCHITECTURE.md  SECURITY.md  DATA_MODEL.md
│   ├── API_SPEC.md  EVALUATION.md  ROADMAP.md  TECH_DECISIONS.md
│   └── adr/                              # one ADR per record in §11
├── .github/workflows/ci.yml
├── docker-compose.yml                    # M1: ingress, web, api, worker, postgres, redis/Valkey (beat added in M3; D40 schedules in M4)
├── .env.example
├── .gitignore  .editorconfig  .pre-commit-config.yaml
├── CLAUDE.md
├── PROJECT_SPEC.md
└── README.md
```

**Module internal layout:** `router.py`, `service.py` (the only public interface to other modules), `repository.py`, `models.py`, `schemas.py`, `tasks.py` where applicable.

---

## 11. Decision records

### 11.1 Decision register

| ID | Decision | Status | Deviation from spec? | Validation still pending |
|---|---|---|---|---|
| D1 | One backend project with API and worker entrypoints | **Approved** | Yes (layout) | — |
| D2 | Git over HTTPS with scoped token via `GIT_ASKPASS` | **Approved with conditions** (§5.4.1) | Yes (method) | Token scoping and revocation fields; git env-config version; askpass behaviour |
| D3 | Org-scoped API paths | **Approved** | Yes (API shape) | — |
| D4 | Opaque server-side sessions; signup model: self-serve organization creation, invite-only joining | **Approved** | No (spec leaves open) | Argon2id parameters |
| D5 | EEIP-managed repository permissions, admin-controlled (depends on D19) | **Approved with conditions** (§5.3.2–5.3.4) | No (spec leaves open) | — |
| D6 | Languages: one first, then one per slice | **Approved** (order approved: Python → TS/JS → Go → Java) | No | Grammar packaging |
| D7 | pgvector for vectors | **Spec-aligned** | No | HNSW filtering, half-precision |
| D8 | Provider-neutral interfaces; **GroqCloud** as initial hosted development LLM; Ollama optional local LLM; LLM and embedding providers independent; external egress off until Owner consent | **Approved** | No | Groq SDK, model capabilities, structured output, streaming, usage reporting, data retention (§9) |
| D9 | Indicators: deterministic subset in MVP | **Approved** | Resolves spec inconsistency | — |
| D10 | Auditor has no source access by default | **Approved** | No | — |
| D11 | Defer CALLS edges | **Approved** | No (spec allows) | — |
| D12 | Fixed roles in code | **Approved** | Yes (spec lists tables) | — |
| D13 | Snapshot model with blob-keyed file versions and `index_snapshots` (depends on D14) | **Approved** | Yes (refines uniqueness key) | DB features in §9 |
| D14 | Postgres job/snapshot tables as source of truth; generation-fenced worker-lease protocol; `clock_timestamp()` clock rule (§2.8.1); **correction A:** expiry-checked heartbeat and timing rules; **correction B:** fenced write transactions, fenced completion, lock order, side-effect rules, revocation/deselection transaction, `deletion_pending` and observed-at guards, unfenced two-phase usage accounting (§2.8.2); **amendment G1:** Celery messages carry `(organization_id, job_id)`, broker trust boundary (§2.8.5); **amendment D14-A2 (v1.0):** reclaim/fenced retry → `cancelled` (`superseded_by_pending`) when a pending sibling exists; exact claim-conflict handling (§2.8.1) | **Approved** (clock rule v0.6; corrections A and B v0.7; G1 v0.9; D14-A2 v1.0) | No | Celery/Redis delivery semantics; SQLAlchemy after-commit hooks; PostgreSQL time functions, timeouts, READ COMMITTED re-evaluation, `FOR SHARE` vs `FOR NO KEY UPDATE` conflicts, partial unique indexes, `ON CONFLICT … WHERE` (§9); timeout values (M4) |
| D15 | Postgres FTS + trigram with identifier splitting | **Spec-aligned** | No | Quality benchmark (M5) |
| D16 | Weighted Reciprocal Rank Fusion with deterministic exact identifier/path match protection; parameters from M6 | **Approved** | No | Benchmark (M6) |
| D17 | Embeddings: in-process local provider for development; HTTP server optional later | **Approved (revised)** | No (spec suggests local model) | Library install size; model licence |
| D18 | Postgres adjacency tables for the graph | **Spec-aligned** | No | — |
| D19 | Next.js as UI only; FastAPI as sole authorization authority; guardrails (§2.4) | **Approved** | No | Next.js forwarding and caching behaviour (§9) |
| D20 | UUIDv7 generated in the application; native `uuid`; chronological ordering and cursors by `(created_at, id)`; database default only if native UUIDv7 is available | **Approved** | No | UUIDv7 source in Python; native UUIDv7 in PostgreSQL (§9) |
| D21 | Repository-scoped RLS for the API role — defence in depth against omitted filters, not an independent boundary (§3.8.4) (depends on D19) | **Approved — conditional** on M5/M6 performance validation; documented fallback (§3.8.3) applies if it fails | No (strengthens spec) | Query-plan performance (M5/M6) |
| D22 | Monorepo trims: no `packages/ui`; generated `packages/api-client` | **Approved** | Yes (layout) | — |
| D23 | Project membership changes: admin-only (A) or leads for own projects (B) | **Approved: option A** (Owner/Admin only) | No | — |
| D24 | Three queues; graph resolution in the publish gate (depends on D14) | **Approved** | No | Publish latency on large repos |
| D25 | **Core:** per-job, repository-scoped, read-only installation tokens; memory-only; never persisted; revoked at job end. **Refinements:** in-job token refresh; credential model — App private key, App JWT, discovery token, sync token; API never mints installation tokens (§5.4.0) | **Core: Approved** — part of D2's approved conditions. **Refinements: Approved** (v0.6) | No | Token request fields, lifetime, revocation; App JWT lifetime; discovery endpoint permissions; token-creation rate limits; multiple App keys (§9) |
| D26 | Withhold stored answers citing repositories the user can no longer access (depends on D19) | **Approved** | No (strengthens spec) | — |
| D27 | Infrastructure only when a milestone needs it | **Approved** | No | — |
| D28 | Graph edge integrity: explicit `scope_type` discriminator, edge-shape constraints, `DEPENDS_ON → package` as the only cross-repository edge, services via `service_mappings`, traversal authorization | **Approved** (revised in v0.4; immutability and package visibility added in v0.5) (depends on D19) | No (strengthens spec) | Five-column composite FKs, CHECK, column-level privileges and trigger behaviour on chosen PostgreSQL version |
| D29 | PR-number input to impact analysis deferred to Release 2; MVP keeps file/symbol input and change description | **Approved** | **Yes** — spec §4.6 lists "pull request" as an MVP impact input | — |
| D30 | Creator-lead rule: an Eng Lead who creates a project automatically becomes its lead (no other permissions granted by this rule) | **Approved** | No | — |
| D31 | Audit atomicity: state changes and their audit events commit or roll back together; audited reads fail closed (§5.6) | **Approved** (v0.6) | No | — |
| D32 | Trusted-proxy IP handling and SSE implementation plan (§2.7.1) (depends on D19); **client-IP part amended by D32-A1 (v1.1)** | **Approved** (v0.6; amended v1.1) | No | Next.js header forwarding/overwrite, SSE buffering, caching defaults; Uvicorn/FastAPI proxy configuration (§9) |
| D33 | "Own projects" = organization role `eng_lead` **and** project role `lead` (A2); Eng Lead usage view limited to own usage until project attribution exists (U2); Eng Lead cannot add/remove project members (D23 option A) (§5.2) | **Approved** (v0.6) | No | — |
| D34 | Per-method project endpoint permissions; Auditor metadata/source boundary; Auditor health views from organization-level metadata with path-free errors (C1); **K1 clarification (v0.7):** Auditors without repository access get an empty catalog and 404 on repository detail (§5.2, §6.2) (depends on D10, D21, D23) | **Approved** (v0.6; K1 v0.7) | No | — |
| D35 | `ingestion_jobs` job scope: four job types; nullable `repository_id` for `discover` only; `installation_id`; `embedding_model_id`; `job_type_valid`, `job_scope`; discovery and deletion partial unique indexes; revised R4 and schema-guard checks (§3.3.4, §3.8) (depends on D14); **amendment D35-A1 (v1.0):** one pending and one running `discover` per installation, shared insert statement, completion hint, no payload (§2.8, §3.3.4) | **Approved** (v0.7; D35-A1 v1.0) | No | Composite-FK and CHECK behaviour on chosen PostgreSQL version; partial-index arbiter (§9.3) |
| D36 | Discovery reconciliation: revoke selected/ready repositories absent from a successfully completed, complete installation listing; failed or partial listings never revoke; observed-at guard with explicit `metadata_observed_at IS NULL` handling (§2.8.2) (depends on D14, D35); **amended in v1.0 (A5 / W-10r):** installation check first; listing presence releases holds; absence yields a hold and repository-level verification before any revocation; only pull observations stamp `metadata_observed_at`; every discover job verifies held repositories | **Approved** (v0.7; amendment A5 v1.0) | No | GitHub listing pagination semantics; W-15r endpoint semantics (§9.3) |
| D37 | Webhook processing in an idempotent `process_webhook` worker task; global `installation_routes` routing table with strict privileges and lifecycle; HMAC before storage; delivery-ID idempotency; unknown-mapping handling; GitHub-initiated revocation after queue latency, admin disconnect immediate (§4.1.1, §3.3.4, §3.8.3) (depends on D14, D21); **amended in v1.0:** A1 reliability (W-1 to W-7), A2 operator replay (W-12r), A3 routing invariant and serialization (W-13r, W-13c), A4 hint model with access holds and verification (W-9r2, W-11r, W-14r2, W-15r, S-1) | **Approved** (v0.7; amendments A1–A4 v1.0) | No | RLS `WITH CHECK` default behaviour; GitHub webhook, installation and token-mint semantics (§9.3); revocation latency (M4) |
| D38 | Separate management-purpose authorization for immediate admin revocation and deselection: role `eeip_lifecycle` (no content grants; column-limited grants on `ingestion_jobs` and `repositories`), command-specific restrictive policies on `app.repo_management_ids`, guard trigger for the fencing increment, `management_repository_ids()` limited to verified Owner/Admin members; `authorized_repository_ids()` and `app.repo_ids` unchanged (§3.8.3.1, §2.8.2, §3.1, §5.3) (depends on D14, D21, D31, D35, D37); **corrections C1–C8 (v0.9):** PostgreSQL ≥ 16 (version open), `current_user` no-op clause, per-revocation-event deletion key, silent-filter safeguards and `SECURITY INVOKER` trigger, column defaults, no `RETURNING`, runtime tests, login-role and pool rules *(status 8 Dec 2026: version selected — PostgreSQL 18, P-4)* | **Approved** (v0.8; corrections v0.9) | No | Runtime checks C7 on the selected PostgreSQL version (§9) |
| D39 | Durable sync requests: `sync_request_generation` / `sync_handled_generation` (+ `sync_requested_at`); API records requests only; worker materialization with `ON CONFLICT DO NOTHING` and `GREATEST`; target chosen after successful claim; `handled` = materialized, not succeeded; follow-up sync for requests during a running sync; completion hint + R4; B1 repository failure → `cancelled`; three-state health view (§2.8.1, §2.8.2, §6.2) (depends on D14, D35, D40) | **Approved** (v0.9) | No | — |
| D40 | Cross-tenant reconcilers: `eeip_scheduler` → `SET LOCAL ROLE eeip_maintenance`; column-limited grants and predicate-bounded permissive SELECT policies; namespaced two-key advisory-lock singletons; frozen candidate-list cycles (`reconciler_cursors`, `reconciler_cycle_items`) with MVCC population boundary; per-organization dispatch to `eeip_worker` with re-validation under organization RLS; recovery by rediscovery; explicit policies for existing maintenance tasks (§2.8.4, §3.1) (depends on D14, D21, G1); **extended in v1.0:** reconciler R8 (A6), `ns_route` lock namespace (W-13c), installation-cleanup and hold-ledger retention discovery | **Approved** (v0.9; extensions v1.0) | No | Advisory-lock key spaces, snapshot semantics, pooler behaviour (§9.3, §9.4) |
| A1 | D37 webhook reliability: W-1 claim generation, lease and fenced processing; W-2r durable compensation; W-3 delivery sweep; W-4 idempotent effects; W-5 replay limits; W-6 terminal-only retention; W-7 column-limited worker UPDATE (§4.1.1, §3.3.4, §3.1) (depends on D14, D31, D37, D40) | **Approved** (v1.0) | No | §9.3 |
| A2 | Operator replay (W-12r): `eeip_operator`, per-person non-inheriting logins, `SET LOCAL ROLE`, transition and identity triggers, same-transaction `operator_audit_events`; replay classified as infrastructure-level operator activity (§4.1.2, §3.1) (depends on D31, D37) | **Approved** (v1.0) | No | `session_replication_role` protection; broker (Q6) |
| A3 | Routing invariant (W-13r) and receipt/replay/cleanup serialization (W-13c) (§3.3.4) (depends on D37, D40) | **Approved** (v1.0); narrow exception to the §3.1 tenant → global FK rule | No | Deferred FK + cascade; advisory locks through the pooler (§9.3) |
| A4 | Webhooks as hints: generation-fenced access holds (W-9r2), readable predicate (W-11r), hold ledger (W-14r2), GitHub verification (W-15r), holds persist during suspension (S-1) (§2.8.6, §5.3.1, §5.4.0) (depends on D14, D25, D31, D37) | **Approved** (v1.0) | No | W-15r live API validation (§9.3) |
| A5 | D36 amendment (W-10r) — see D36 | **Approved** (v1.0) | No | §9.3 |
| A6 | Unverified-hold reconciler R8 (R8r) via D35-A1 discovery requests (§2.8.4) (depends on D35-A1, D40) | **Approved** (v1.0) | No | §9.4 |
| A7 | D35-A1 and D14-A2 — see D35, D14 | **Approved** (v1.0) | No | §9.3 |
| A8 | Privilege inventory PN-1 (explicit grants, no default privileges, allow-list test) and policy guard PN-3a (preserves D38 and D40) (§3.1.1, §3.8.7) | **Approved** (v1.0) | No | §9.2 |
| A9 | Revocation semantics RL-1 to RL-5 — **design definitions only**; implementation M5/M7; thresholds after M4 measurement (§5.3.7) | **Approved** (v1.0) | No | Snapshot-oracle functions (§9.3); latency set-up (§9.4) |
| OD-4 | Repository-assignment behaviour after revocation (Option A remove vs Option B preserve with server-side confirmation) | **Deferred** — decision required **before M3**; Option B not implemented in v1.0; D38 grant list unchanged | — | — |
| DD-1 | Initial discovery hand-off after the install callback (durable request, worker materialization via the unchanged D35-A1 statement, recovery DD-1a or DD-1b) (§3.3.4) | **Pending — M3 prerequisite** | No | — |
| D32-A1 | Trusted ingress for the client IP: EEIP-operated nginx ingress overwrites `X-Forwarded-For` with the socket peer, removes `X-Real-IP`/`Forwarded` and sets a high-entropy marker (never logged, never returned to browsers, overwritten if client-supplied); Next.js keeps forwarding headers only with a valid marker (header hygiene, D19 unchanged; fail closed); FastAPI trusts only the Next.js address; `edge`/`app`/`internal` network isolation; six M1 containers; tests IP-1 to IP-13 (§2.5, §2.7.1, §7) (amends D32; depends on D19, D27) | **Approved** (v1.1, 27 Nov 2026) | No | Production ingress or load-balancer behaviour (with Q6); marker rotation (IP-10, M1) |

D21's description was corrected in v0.3: it is defence in depth against omitted filters, not an independent security boundary. It is approved on that basis and remains conditional on M5/M6 performance validation; all D21 limitations in §3.8.4 stand.

**Register rule (Approved, v0.6):** an approved decision may not depend on a Proposed decision. "Depends on" notes in the table make these relationships explicit; every dependency listed is on an approved decision.

**Status note:** approval covers architectural direction only. Every item in the "Validation still pending" column remains open until §9 validation (not started) or the named milestone completes it.

**Dependency note (v1.0):** R8 (A6) depends on D35-A1 (A7): R8 requests verification only by inserting a discover request through the shared D35-A1 statement, and relies on the pending/running split so that a request arriving during a running discovery creates a follow-up job instead of being dropped. D35-A1 in turn depends on D14-A2 for reclaiming a running discover job while a pending one exists. All three are approved together.

**Approved defaults, accepted limitation and operational decisions** (from §12):

| ID | Decision | Status | Validation still pending |
|---|---|---|---|
| EGR | External **embedding** egress disabled until explicit organization Owner consent (external LLM egress: same rule, approved under D8) | **Approved** | — |
| L1 | Accepted limitation: no database-enforced boundary against a compromised API process in MVP; revisit with enterprise requirements | **Accepted for MVP** | — |
| Q1 | Publish snapshots before embeddings complete (lexical first) | **Approved** | — |
| Q2 | Commit history window: last 12 months, configurable | **Approved** | — |
| Q3 | Hard deletion within 24 hours of revocation | **Approved** | Verified in M12 deletion test |
| Q4 | Conversation retention 90 days; conversations deleted when a member is removed | **Approved** | — |
| Q5 | Email provider chosen at M2; mail catcher in development | **Approved** (provider itself still to be selected at M2) | Provider terms (§9) |
| Q6 | Eventual hosting target deferred | **Approved** (deferral). **8 Dec 2026:** hosting **model approved** — managed PostgreSQL; the concrete provider and region remain **deferred** to the shared-deployment stage (same deadline) and must offer PostgreSQL 18 with pgvector ≥ 0.8.1 | §9.7 provider checks |
| Q7 | Initial MVP targets: search p95 < 1.5 s; answer first token < 4 s; repository ≤ 2 GB / 200k files; push-to-lexically-searchable < 5 min | **Approved as initial targets** | Not yet measured — M6, M7, M12 |
| Q8 | No platform-operator access to tenant data by default; audited break-glass only | **Approved** | — |
| Q9 | Query-time embeddings via the provider abstraction; in development the API lazily loads the same small in-process model. **Packaging correction (v0.6):** `local-embeddings` group also installed in the API image when in-process query embedding is configured; model ID/version check; single API process in development (§4.7) | **Approved** (packaging correction approved in v0.6) | API memory footprint (M6) |

### 11.2 Records for deviations and security-relevant decisions

Each record will be copied into `docs/adr/` at M1.

---

#### D1 — One backend project with two entrypoints · Approved · Deviation

- **Context:** the spec layout has `services/api` and `services/worker`. Both need the same models, migrations, authorization and domain logic.
- **Decision:** one Python project `services/backend` producing one image with two targets/commands (`api`, `worker`).
- **Rationale:** a single source of truth for models, migrations and authorization; no shared-library packaging; workers still deploy and scale independently.
- **Trade-offs:** the API image contains worker-only code (partly mitigated by the optional `local-embeddings` dependency group, installed in the worker target and in the API target only when in-process query embedding is configured — Q9 packaging correction); module discipline must be enforced by review and import rules rather than by repository boundaries.
- **Alternatives:** two projects plus a shared Python package (more packaging and version drift); spec layout with duplicated models (rejected).

#### D2 — Git ingestion with scoped tokens · Approved with conditions · Deviation

- **Context:** the spec says "fetch changed files" without fixing a method. Fetching through the REST Contents API costs one call per file and hits rate limits on real repositories.
- **Decision:** blobless partial fetch over HTTPS using a per-job installation token scoped to one repository and read-only permissions, supplied through `GIT_ASKPASS` in the git subprocess environment; REST/GraphQL for metadata.
- **Conditions (from review):** tokens never in remote URLs, `.git/config`, process arguments, logs or persistent storage; explicit cleanup and worker isolation (§5.4).
- **Rationale:** far fewer API calls; cheap diffs and history for ownership and hotspots; incremental sync based on SHAs is natural.
- **Trade-offs:** git binary and workspace management in workers; the token is briefly present in one subprocess's environment (residual risk accepted with isolation controls); workspace disk usage.
- **Alternatives:** REST/GraphQL file fetching (rate limits, no cheap history); `http.extraHeader` via environment config (equivalent exposure; fallback); token in URL (rejected).
- **Validation pending:** request fields for scoping, revocation endpoint, git version for environment-based config, askpass behaviour.

#### D3 — Org-scoped API paths · Approved · Deviation

- **Context:** spec routes are flat (`/projects`) and also require that client-supplied organization IDs are never trusted.
- **Decision:** `/api/v1/orgs/{org_id}/…` with membership verified on every request.
- **Rationale:** tenant explicit in every call, easy to audit and test, simple caching and routing.
- **Trade-offs:** longer URLs; clients must know the org ID (from `/me`).
- **Alternatives:** `X-Organization-Id` header (implicit, easy to forget in tests); org stored in session (awkward for multi-org users).

#### D5 — EEIP-managed repository permissions · Approved with conditions

- **Context:** GitHub has its own permission model; mirroring it needs per-user GitHub authorization and continuous sync.
- **Decision:** access comes from EEIP project assignments; Owners/Admins can read all selected repositories.
- **Conditions (from review):** security implications documented (§5.3.2); assignment admin-controlled, confirmed for private repositories, audited, and tested (§5.3.3–5.3.4); no authorization bypass (layered enforcement, §5.3.1, §3.8).
- **Trade-offs:** EEIP access can diverge from GitHub; offboarding must be done in EEIP too.
- **Alternatives:** full mirroring (complex, more GitHub permissions, deferred); optional GitHub-access restriction per repository (deferred).

#### D12 — Fixed roles in code · Approved · Deviation

- **Context:** the spec lists `roles / permissions` tables.
- **Decision:** five fixed roles stored on `organization_members.role`; permission matrix as a versioned code module with generated tests.
- **Rationale:** less UI, migration and test surface; permissions reviewed in code review.
- **Trade-offs:** no custom roles until added later (additive change).
- **Alternatives:** DB-configured roles now (more surface, little MVP value).

#### D13 — Snapshot model · Approved · Deviation (refinement)

- **Context:** the spec suggests uniqueness on `repository_id + commit_sha + file_path + chunk_index`, which duplicates unchanged files for every commit.
- **Decision:** blob-keyed `file_versions`, `index_snapshots`, a publish gate with tree verification, atomic switch, enrichment after publish (§3.2).
- **Rationale:** no duplication; idempotent retries; citations provably resolve to the exact commit; graph switches atomically with code.
- **Trade-offs:** more tables and a more complex publish step; single active snapshot only in MVP.
- **Alternatives:** per-commit chunk copies (storage and embedding cost); mutable in-place updates (no atomicity, citations can drift).

#### D17 — Embedding runtime · Approved (revised)

- **Context:** v0.1 proposed a separate HTTP embedding server to keep PyTorch out of the worker image. Review asked to avoid an extra service in initial development while keeping the abstraction.
- **Decision:** `EmbeddingProvider` with `InProcessEmbeddingProvider` (development default, inside `embed` workers for chunks and inside the API for query embedding per Q9; optional dependency group installed accordingly), `FakeEmbeddingProvider` (tests/CI), hosted adapters (consent-gated), and `HttpEmbeddingProvider` as an independently deployable option for later scaling.
- **Rationale:** no extra service now; CI stays fast; scaling path preserved.
- **Trade-offs:** larger worker image and per-process model memory; mitigated by low `embed` concurrency and the optional dependency group.
- **Alternatives:** HTTP server from day one (extra service); hosted-only embeddings (egress and cost).

#### D21 — Repository-scoped RLS · Approved — conditional on M5/M6 performance validation

- **Context:** review requires that a private repository is never exposed through an authorization bypass. The v0.3 review pointed out that `app.repo_ids` is application-supplied, so RLS based on it is not independent of the application.
- **Decision:** restrictive RLS policy on content tables for `eeip_api`, using `app.repo_ids` set per transaction by one context function from `authorized_repository_ids()`; workers use a separate role limited to organization scope. The application predicate remains **mandatory** in every content query.
- **Security claim (exact):** defence in depth against **accidentally** omitted authorization filters, missing context and leftover pooled context. **No claim** of protection against a wrong authorization result, arbitrary SQL, SQL injection or a compromised API process (§3.8.4).
- **Rationale:** cheap, declarative second check for the most likely failure mode (a forgotten filter in new code).
- **Trade-offs:** possible query-plan impact; large arrays for admins; more complex migrations; risk of over-trusting it — mitigated by testing the application layer alone (§3.8.7).
- **Remaining limitation:** a compromised API process can read data reachable by `eeip_api`. Stronger boundaries (signed context verified in the database, per-tenant roles, separate data-access service) are [Future] options, not planned for MVP.
- **Alternatives:** organization-level RLS only (v0.1) — retained as fallback if performance fails validation.

#### D28 — Graph edge integrity · Approved (revised in v0.4 and v0.5)

- **Context:** v0.2 edge FKs checked only the organization of each endpoint, so an edge could connect nodes in two different repositories of the same organization. v0.3 fixed this with a `scope_key`, but told repository scope and organization scope apart by assuming repository and organization UUIDs are never equal.
- **Decision:** each node has an explicit `scope_type` (`repository` | `organization`) and a non-null `scope_key`, tied together by CHECK `node_scope`. Each edge stores copies of both endpoints' `scope_type`, `scope_key` and `node_type`, verified by five-column composite FKs. CHECK `edge_shape` lists every allowed shape and compares `scope_type` explicitly. The only cross-repository shape in MVP is `DEPENDS_ON` from a `repository` node to an organization-scoped `package` node. Service links remain in `service_mappings`. File-derived edges must reference a source file version of the same repository. Traversal applies repository authorization at every step and computes aggregates over authorized rows only (§3.8.6).
- **Immutability (v0.5):** node identity columns and edge identity columns (including `graph_edges.id`) never change; enforced by column privileges (application roles), `BEFORE UPDATE` triggers (all roles while enabled; disabling requires table ownership and a reviewed migration) and `ON UPDATE NO ACTION` FKs (referenced nodes); identity changes are delete plus re-create.
- **Shared package visibility (v0.5):** a `package` node is visible only through an active `DEPENDS_ON` edge from an authorized repository; otherwise 404 identical to a non-existent node. Enforced by the application only (organization-scoped nodes pass the repository RLS policy), so covered by dedicated disclosure tests.
- **Rationale:** the database rejects invalid cross-repository edges and identity changes regardless of application context and regardless of UUID values; no extra services. The two small immutability triggers are the only procedural elements and exist because column privileges do not bind the table owner or maintenance role.
- **Trade-offs:** six extra columns per edge, wider FK indexes and a longer CHECK constraint; two triggers to maintain; a new edge shape requires a migration (intended — new cross-repository relationships should be a reviewed decision).
- **Alternatives:** relying on UUID distinctness (v0.3 — rejected in review); trigger-based validation (procedural, easier to bypass in maintenance code); application-only validation (no database guarantee).

#### D8 — LLM providers for development · Approved

- **Decision:** GroqCloud is the initial hosted LLM provider for development; Ollama remains the optional local LLM. Both sit behind `LLMProvider`. `EmbeddingProvider` is a separate interface with separate configuration (embeddings stay in-process by default, D17).
- **Egress:** external provider calls, including GroqCloud, stay disabled by default until an organization Owner gives explicit consent, which is recorded. Development uses public or synthetic repositories only.
- **Rationale:** a hosted provider for realistic answer quality during development, with a local option for offline and fully private use; provider independence preserved.
- **Trade-offs:** model catalogue and capabilities may change; structured-output support must be validated per model before relying on it for citations.
- **Validation pending (§9):** Groq SDK, model capabilities, structured output, streaming, usage reporting, data retention and training policies.

#### D22 — Monorepo trims · Approved · Deviation

- **Decision:** omit `packages/ui` until a second frontend exists; replace hand-written `packages/shared-types` with generated `packages/api-client`.
- **Rationale:** avoids empty packages and drift-prone duplicated types.
- **Trade-offs:** none significant; both can be added later.

#### D23 — Who manages project membership · Approved (option A)

- **Context:** adding someone to a project grants access to its repositories, so membership is an access grant.
- **Option A (recommended):** Owner/Admin only in MVP.
- **Option B:** Eng Leads may add or remove existing org members on their own projects (audited), but cannot assign repositories.
- **Trade-off:** A is safer and simpler; B reduces admin workload.

#### D24 — Queue layout and graph resolution in publish gate · Approved

- **Decision:** queues `sync`, `embed`, `maintenance`; parsing and graph resolution inside the sync job before publish.
- **Rationale:** workspace and token never leave one job; graph and code switch atomically; fewer moving parts.
- **Trade-offs:** longer publish for large repositories; separable later if measurements show a need.

#### D26 — Withholding stored answers after access loss · Approved

- **Decision:** messages whose cited repositories are no longer all readable by the user are returned without content.
- **Rationale:** stored answers are derived from code; access loss must apply to them.
- **Trade-offs:** users lose history they previously saw; acceptable for a security-first product.

#### D14 — Job state and generation-fenced leases · Approved (clock rule approved in v0.6)

- **Decision:** PostgreSQL `ingestion_jobs` is the source of truth; Celery/Redis carries job IDs only. Enqueue after commit; atomic claim incrementing `lease_generation`; heartbeats bound to the generation; reconciler that re-enqueues lost messages and reclaims expired leases by incrementing the generation; partial unique indexes for at most one pending and one running sync per repository; publish fencing after locking the job row then the repository row, verifying generation, running status, `lease_expires_at > clock_timestamp()`, repository status and base commit. All lease arithmetic uses `clock_timestamp()` (§2.8.1).
- **Rationale:** survives Redis loss and worker crashes; duplicate deliveries are harmless; a stale worker cannot publish, even when its lease expired during a lock wait.
- **Trade-offs:** more columns and a reconciler; lease values need tuning (M4).
- **Alternatives:** Celery result backend as state (not durable or queryable); PostgreSQL-only queue (deviates from the spec's Redis + Celery stack); Temporal (extra service, conflicts with D27); `now()`-based expiry checks (pass incorrectly after lock waits).

#### D16 — Search fusion · Approved

- **Decision:** weighted Reciprocal Rank Fusion with arm weights by question class, plus deterministic exact-match protection (exact symbol name, qualified name, full path or file name matches in authorized repositories pinned first, capped). k, weights and cap from the M6 benchmark.
- **Rationale:** no score calibration; tolerant of pending embeddings; protects exact identifier lookups. **Trade-offs:** pinning may over-promote common names — capped and benchmarked.

#### D19 — UI/authorization boundary · Approved

- **Decision:** Next.js is UI only; FastAPI is the sole authorization authority. No authorization in Next.js middleware; no data-touching server actions or route handlers; authenticated data fetched client-side; no caching of authenticated responses. Forwarding and streaming details: D32.
- **Rationale:** one enforcement point for D5, D21, D26, D28 and D34. **Trade-offs:** less use of Next.js server features.

#### D20 — Primary keys · Approved

- **Decision:** UUIDv7 generated in the application by one helper; native `uuid` columns; chronological ordering and cursors by `(created_at, id)`; database default only if native UUIDv7 is available, otherwise none. Idempotency stays on natural unique keys.
- **Rationale:** index locality on large tables; ID known before insert; non-enumerable. **Trade-offs:** 16-byte keys; IDs reveal approximate creation time (low sensitivity; authorization never relies on ID secrecy).

#### D25 — GitHub credentials · Core Approved (part of D2) · Refinements Approved (v0.6)

- **Core:** per-job, repository-scoped, read-only installation tokens; memory only; never persisted; revoked at job end.
- **Refinements:** in-job refresh before expiry (never across jobs); credential model distinguishing the securely stored App private key, the memory-only App JWT, the metadata-only discovery token and the repository-scoped sync token; the API never mints installation tokens (§5.4.0).
- **Rationale:** least privilege per job type; closes the discovery gap; reliable long jobs. **Validation pending:** §9 GitHub items.

#### D29 — PR-number input deferred · Approved · Deviation

- **Context:** spec §4.6 lists "pull request" as an impact-analysis input; MVP App permissions exclude pull requests.
- **Decision:** defer PR-number input to Release 2; keep file/symbol input and change description in MVP.
- **Rationale:** least privilege; no extra token type; consistent with the spec's "later PR metadata". **Trade-offs:** users enter changed files manually in MVP.

#### D30 — Creator-lead rule · Approved

- **Decision:** an Eng Lead who creates a project is added as its `lead` in the same transaction (audited, reason `creator`). The rule grants no other permissions; all lead rights come from §5.2 and D23 option A.

#### D31 — Audit atomicity · Approved (v0.6)

- **Decision:** state-changing operations write audit events in the same transaction; audited reads commit their audit event before returning data and fail closed; no-state-change events use their own transaction; background jobs follow the same rule (§5.6).
- **Rationale:** a trustworthy audit trail. **Trade-offs:** audit-table health becomes operationally critical.

#### D32 — Trusted-proxy IP handling and SSE plan · Approved (v0.6)

- **Decision:** Next.js overwrites forwarded-IP headers; middleware may normalize headers only (never authorization); FastAPI is internal-only and trusts forwarded headers only from configured proxies; SSE headers `private, no-store, no-transform`, `X-Accel-Buffering: no`, keep-alives; M1 smoke test; `stream: false` fallback; a pass-through route handler needs separate approval (§2.7.1).
- **Rationale:** correct audit IPs and rate limiting; no cross-user caching of streams. **Trade-offs:** middleware exception requires review discipline; fallback degrades UX.
- **Amended by D32-A1 (v1.1):** the client-IP statement above ("Next.js overwrites forwarded-IP headers") is superseded; see the D32-A1 record. The SSE, caching and FastAPI trust-rule parts stand unchanged.

#### D32-A1 — Trusted ingress for the client IP · Approved (v1.1, 27 Nov 2026)

- **Context:** P-7 runtime validation (26 Nov 2026) showed that Next.js 16.4.6 rewrites pass `X-Forwarded-For`, `X-Real-IP` and `Forwarded` verbatim, add no observed peer address, and that its request proxy file has no access to the client's socket address. Next.js can strip headers but cannot supply the client IP, so D32's client-IP statement cannot be implemented and M1's forwarded-IP acceptance test could not pass.
- **Decision:** an EEIP-operated nginx ingress is the single trust anchor for the client IP. It overwrites `X-Forwarded-For` with `$remote_addr` (never appends), removes `X-Real-IP` and `Forwarded`, and sets `X-EEIP-Ingress-Token`, a high-entropy server-side secret (≥ 256 random bits) injected at start-up, overwriting any client-supplied value and hidden from all responses. Next.js performs header hygiene only (D19): it always removes the marker, `X-Real-IP` and `Forwarded`, and keeps `X-Forwarded-For` only when the marker matches (constant-time; missing or short configured token fails closed). FastAPI trusts forwarding headers only from the Next.js container's fixed address. Networks `edge`/`app`/`internal` keep FastAPI and Next.js unreachable except through the ingress; only the ingress publishes a port. The marker is never committed, logged or sent to a browser; rotation uses a two-value acceptance window. Local development: a host browser appears as a Docker gateway address; automated tests use a client container with a known address. Production ingress or load-balancer behaviour is settled with Q6 (real-IP handling restricted to the load balancer's range if it appends).
- **Rationale:** the only component that observes the client's socket address is the first hop; making it EEIP-operated and isolating every later hop gives a verifiable chain of trust. The marker closes the residual case of a workload on the `app` network bypassing the ingress (shown in the spike).
- **Evidence:** tests IP-1 to IP-9, IP-11 and IP-12 passed in the pre-M1 spike (`docs/TECH_DECISIONS.md`).
- **Trade-offs:** one more container from M1 (six instead of five; D27 unchanged, because M1's own acceptance test needs it); one more secret to manage and rotate.
- **Unchanged:** D19 (Next.js remains UI only; no authorization in its proxy file), D27, the SSE and caching parts of D32, and all other decisions.
- **Alternatives rejected:** Next.js overwriting headers (not possible — evidence above); stripping headers in Next.js only (safe but loses the client IP); a custom Next.js server (an exception to D19 and unverified); trusting `X-Forwarded-For` from any internal peer (spoofable by any workload, shown in the spike).

#### D33 — "Own projects" and Eng Lead usage · Approved (v0.6)

- **Decision:** "own projects" = organization role `eng_lead` **and** project role `lead` (A2); Eng Lead usage view limited to own usage until project attribution exists (U2, revisit at M7); Eng Lead cannot add or remove project members (D23 option A).
- **Rationale:** no role expansion in either direction; matches the schema (no project attribution in `model_usage_events`).

#### D34 — Project endpoint permissions and Auditor boundary · Approved (v0.6)

- **Decision:** per-method project endpoints (§6.2): list returns the caller's projects (Owner/Admin/Auditor: all); details for project members, Owner, Admin, Auditor, otherwise 404; PATCH name/description for Owner/Admin or an own-project lead; DELETE Owner/Admin only. Auditors see project and repository metadata, never source or source-derived data (D10). Auditor health views use organization-level tables with path-free errors; job- and snapshot-level detail only for users with repository access (C1). No new RLS mechanism (D21 unchanged).
- **Rationale:** closes the DELETE ambiguity and a repository-name leak through project details; keeps D10 and D21 intact.
- **K1 clarification (v0.7):** Auditors without repository access receive an empty repository catalog and 404 on repository detail; access-review and C1 health visibility unchanged; no permission expansion.

#### D14 corrections A and B · Approved (v0.7)

- **A — Heartbeat expiry:** the heartbeat additionally requires `lease_expires_at > clock_timestamp()`, runs on a separate connection with bounded `lock_timeout`/`statement_timeout`, and its interval is at most one third of the lease. An expired lease can never be revived, even before the reconciler reclaims it (§2.8.1).
- **B — Fenced writes:** every job write transaction first locks and checks its job row (generation, `running`, unexpired lease) and, for repository-scoped jobs, the repository row (status and `deletion_pending`); completion is fenced the same way; lock order is job rows before repository rows; fenced writes have strict duration limits and database timeouts; provider usage is recorded in unfenced two-phase rows keyed by a stable `provider_call_id`. Per-job-type rules, the revocation/deselection transaction, `deletion_pending` and observed-at guards, GC with `last_touched_at`, and lifecycle race tests are in §2.8.2–§2.8.3.
- **Rationale:** a stale worker can neither revive its lease nor commit any write after being fenced out; deletion cannot race new content; every billable call is accounted for.
- **Trade-offs:** more locking discipline and timeouts to tune (M4); one extra indexed check per write transaction.

#### D35 — Ingestion job scope · Approved (v0.7)

- **Decision:** exactly four job types with required/forbidden relationships enforced by `job_scope` (§3.3.4); `repository_id` nullable only for `discover`; `installation_id` (composite FK) for `discover`; `embedding_model_id` for `embed`; one active discovery per installation and one active deletion per repository; R4 extended to CHECK-guaranteed non-null columns, enforced by the schema guard.
- **Rationale:** discovery jobs become representable without weakening tenant integrity; the approved background model switch gets an explicit target.
- **Trade-offs:** a new job type requires a migration (intended).
- **Amendment D35-A1 (v1.0):** "one active discovery per installation" becomes one pending and one running per installation (A7 record below). The four job types and `job_scope` are unchanged.

#### D36 — Discovery reconciliation · Approved (v0.7)

- **Decision:** a discovery job revokes selected/ready repositories absent from a successfully completed, complete listing, via the revocation transaction; failed or partial listings never revoke; the observed-at guard (with explicit `IS NULL` handling) prevents acting on a listing older than webhook observations.
- **Rationale:** a missed removal webhook can no longer leave de-scoped content readable. Paginated listings are not atomic; the conservative guard and later runs correct anomalies; errors fail closed.
- **Trade-offs:** a rare false revocation requires admin re-selection.
- **Amendment A5 (v1.0):** absence from a complete listing no longer revokes directly; it places an access hold and triggers repository-level verification, so a pagination miss causes at most a short hold, never a false revocation (A5 record below). Fail-closed handling of failed or partial listings is unchanged.

#### D38 — Management-purpose authorization for admin lifecycle operations · Approved (v0.8)

- **Context:** v0.7 left open that the API's admin revocation/deselection transaction runs under `repo_scope_api`, while `authorized_repository_ids()` excludes repositories in `discovered`, `selected` or `error` status or without a published snapshot. For those repositories the job `UPDATE` would silently match zero rows (active jobs not fenced) and the deletion-job `INSERT` would fail.
- **Decision:** a separate management-purpose mechanism (§3.8.3.1): the non-inheriting role `eeip_lifecycle`, assumed with `SET LOCAL ROLE` only inside the lifecycle transaction; no privilege on any content table; column-limited grants on `ingestion_jobs` and `repositories`; command-specific restrictive policies on the transaction-local `app.repo_management_ids`; a guard trigger enforcing the exact +1 fencing increment; context produced only by `management_repository_ids()` for verified Owner/Admin members and resolved under organization RLS. Audit is written as `eeip_api` in the same transaction. Admin actions stay synchronous; GitHub-initiated revocation stays in the D37 worker path.
- **Rationale:** a second setting alone would not work, because `repo_scope_api` (restrictive, `FOR ALL TO eeip_api`) would still AND-block the rows; switching to a role the content policy does not target, with its own narrower policies and no content grants, removes the block without widening content access.
- **Preserved:** `authorized_repository_ids()`, `app.repo_ids` and content authorization; organization RLS and composite tenant integrity; D21's claims and M5/M6 condition; D31 audit atomicity; D14 fencing and B3 lock order; D23, D33, D34, D37 unchanged.
- **Trade-offs:** one more role, five policies and one trigger to maintain; correctness depends on PostgreSQL role-inheritance semantics, which must be verified (§9) and are guarded by the schema guard and tests.
- **Alternatives rejected:** widening `authorized_repository_ids()` or `app.repo_ids` (would grant content access to unindexed repositories); a second setting OR-ed into `repo_scope_api` (couples content and management scopes in one policy); routing admin actions through a worker (asynchronous; conflicts with immediate admin disconnect); `BYPASSRLS`, membership in `eeip_worker`, or a broad `SECURITY DEFINER` function (excessive privilege).
- **Corrections C1–C8 (Approved, v0.9):** C1 PostgreSQL ≥ 16, no fallback, major version still open *(status 8 Dec 2026: PostgreSQL 18 selected — P-4)*; C2 `current_user <> 'eeip_lifecycle' OR …` no-op clause in every lifecycle policy (safe whatever policy-applicability semantics apply to non-inheriting members); C3 deletion-job idempotency key per revocation event (a per-repository key would block later deletions); C4 assertions on `current_user` and repository row count, no savepoints, `SECURITY INVOKER` trigger; C5 defaults for columns outside the lifecycle INSERT list; C6 no `RETURNING`; C7 runtime checks for behaviour the documentation does not settle; C8 session-user, role-default and pool-reset rules. Scope unchanged: `eeip_lifecycle` remains limited to revocation/deselection.

#### D39 — Durable sync requests · Approved (v0.9)

- **Context:** the API cannot create sync jobs for repositories outside `app.repo_ids` (`selected`, `error`) under `repo_scope_api`, and D38 is limited to lifecycle operations.
- **Decision:** the API records a request by incrementing `repositories.sync_request_generation` in the selection/reindex transaction (with audit); a worker materializes it under organization scope (`ON CONFLICT DO NOTHING` into the pending-sync index, then `sync_handled_generation = GREATEST(…)`), with a completion hint and the R4 reconciler for recovery. A sync job's target is chosen after its successful claim, so any run claimed after a request committed satisfies it; a request arriving during a running sync produces a follow-up pending sync. `sync_handled_generation` means *materialized*, not *succeeded*. Health shows request-pending, job queued/running and last-sync-outcome separately. B1 repository-condition failures cancel the job.
- **Rationale:** no privilege expansion; PostgreSQL remains the source of truth (D14); requests cannot be lost or overwritten by older workers (monotonic counters, no timestamp identity).
- **Trade-offs:** a short, bounded delay before the job exists (hint: seconds; worst case one R4 cycle); occasionally one redundant follow-up sync.
- **Alternatives rejected:** extending `eeip_lifecycle` with sync-job creation (widens D38); timestamp-based request identity (ties and clock steps can lose requests).

#### D40 — Cross-tenant reconcilers · Approved (v0.9)

- **Context:** reconcilers (R1 lease/lost-message, R2 drift, R3 embedding, R4 sync request) must find candidates across organizations, but `eeip_worker` is organization-scoped and v0.8 did not state how cross-tenant maintenance tasks pass organization RLS (G2).
- **Decision:** discovery by `eeip_maintenance` (assumed per transaction by the login role `eeip_scheduler` via `SET LOCAL ROLE`; non-inheriting membership) using column-limited grants and predicate-bounded permissive SELECT policies; namespaced two-key advisory-lock singletons per reconciler; **frozen candidate-list cycles** (`reconciler_cursors`, `reconciler_cycle_items`) whose population is the single-statement MVCC snapshot at cycle initialization, with cursor advancement that skips ineligible items and guarantees completion within `ceil(item_count/batch)+1` batches; per-organization dispatch to `eeip_worker` tasks that re-validate current eligibility under organization RLS; recovery by rediscovery in the next cycle; explicit command-specific policies for the existing approved maintenance tasks.
- **Rationale:** a defensible population boundary (no clock, `created_at`, transaction-duration or ID-ordering assumptions); bounded cycles; no `SECURITY DEFINER` and no `BYPASSRLS`; maintenance discovery separated from tenant-scoped business operations.
- **Trade-offs:** per-cycle writes of candidate identifiers (largest for R2); two bookkeeping tables; recovery of a lost dispatch waits up to one further cycle.
- **Alternatives rejected:** wrap-on-short-batch keyset scan (can starve under continuous arrivals); key high-water mark with `created_at` cutoff (late-committing transactions can enter a frozen population); conservative timestamp cutoff with maximum transaction duration (depends on unenforceable global assumptions). Inserting-transaction ID with snapshot visibility (`xid8`) remains a documented fallback if per-cycle write volume ever matters.

#### D37 — Webhook processing and installation routing · Approved (v0.7)

- **Decision:** the API verifies HMAC on the raw body, records each delivery once with minimal `event_data`, and enqueues `process_webhook`; the worker routes through the global `installation_routes` table (API INSERT only in the install callback; worker SELECT only; maintenance DELETE — removed in v1.0 by A3, routes now go only by cascade; kept for the installation's lifetime), handles unknown mappings by bounded retry then `ignored`, and processes installation lifecycle events idempotently.
- **Rationale:** resolves the conflict between webhook handling and RLS (no organization context, no user from which to derive repository scope) without adding a privileged API path.
- **Trade-offs:** **GitHub-initiated revocation takes effect after queue processing latency**; admin-initiated disconnect stays immediate.
- **Amendments (v1.0):** see the A1–A4 record below.

#### v1.0 amendments A1–A9 · Approved (24 Nov 2026)

- **A1 — D37 webhook reliability (W-1 to W-7).** *Context:* v0.9 had no recovery for deliveries stuck in `received` or `processing`, no fencing token, retention without a status condition and no terminal state, so a GitHub revocation could silently never apply. *Decision:* generation-fenced claims with a lease; effects and `processed` commit together; `retry_wait`/`failed` with bounded attempts; durable compensation flagged in the same statement that sets `failed` (TX-D or TX-E) and executed by TX-H in job → repository order; a sweep that owns its dispatch stamp; idempotent effects; replay limits; terminal-only retention; column-limited worker UPDATE. *Trade-offs:* more columns and states on `webhook_deliveries`; `beat` from M3.
- **A2 — Operator replay (W-12r).** *Decision:* replay is infrastructure-level operator activity recorded atomically in `operator_audit_events`; per-person non-inheriting logins with `SET LOCAL ROLE eeip_operator`; transition trigger allow-listed by `current_user`; identity from `session_user`. *Rationale:* replay changes no tenant data; tenant effects are audited atomically where they occur. *Alternative rejected:* tenant audit in TX-F (fails for unrouted rows, mixes actor models).
- **A3 — Routing invariant (W-13r, W-13c).** *Decision:* organization-bound deferrable `NO ACTION` FK from installations to routes (PostgreSQL never defers `RESTRICT`); cleanup only by deleting the installation and cascading; maintenance loses route DELETE; shared/exclusive `ns_route` locks for receipt, replay and cleanup. *Rationale:* a missing route provably means no repository can be affected, so `unrouted`/`unroutable` outcomes are safe. *Not included:* R7 integrity reconciler (optional, §12.6).
- **A4 — Webhooks as hints (W-9r2, W-11r, W-14r2, W-15r, S-1).** *Context:* v0.9 applied payloads as current state and stamped processing time as observation time, so a stale or out-of-order event could revoke and hard-delete a re-added repository. *Decision:* non-destructive, generation-fenced access holds with an insert-only ledger; verification with documented GitHub endpoints only; release and revocation only for the generation a verification captured, with installation, lifecycle and observation guards; readable predicate excludes held repositories; holds persist during suspension. *Trade-offs:* a stale hint causes a short read outage; a GitHub outage keeps hinted repositories unreadable (not deleted).
- **A5 — D36 amendment (W-10r).** *Context:* a complete but non-atomic paginated listing could revoke a present repository. *Decision:* presence authoritative, absence a candidate only; installation check first; every discover job verifies held repositories.
- **A6 — R8 (R8r).** Unverified holds are re-verified through D35-A1 discover requests and the D14-fenced discover job; completion repeats every D14 predicate and asserts one row.
- **A7 — D35-A1 and D14-A2.** *Context:* v0.9's single active-discover index dropped discover requests during a running discovery; v0.9's reconciler could not move a running job to `retry_wait` while a pending sibling existed (stuck `sync` jobs). *Decision:* one pending and one running discover per installation with a shared insert and completion hint; reclaim to `cancelled` (`superseded_by_pending`) when a pending sibling exists; exact claim-conflict protocol (full rollback, SQLSTATE plus constraint name, no savepoints).
- **A8 — PN-1 and PN-3a.** *Context:* v0.9 described worker "DML" without explicit grants; a natural table-level implementation would make every column restriction ineffective. *Decision:* explicit, column-level grants only; no default privileges; allow-list schema guard; policy guard that preserves D38's restrictive no-op lifecycle policies and D40's predicate-bounded maintenance exception.
- **A9 — RL-1 to RL-5.** Design definitions of revocation timestamps, snapshot-ordered P1 and the bounded tail P2, the readable-predicate helper, the SSE re-check, the cache rule and test classes; implementation at M5/M7; thresholds after M4 measurement. No zero-byte-after-T2 claim.

---

## 12. Decision approvals

### 12.1 Approved decisions (v0.2 to v0.9)

**Approved:** **D2** (with token-security conditions), **D5** (with documentation, admin control, audit and tests), **D6** (one language first), **D17** (revised), **D27** (infrastructure only when needed) — unchanged since v0.2; **D8** (GroqCloud as initial hosted development LLM, Ollama optional local, providers independent, external egress off until Owner consent) — approved in v0.4.

**Approved at the architecture approval stage (v0.5),** using the recommendations previously documented in this table. Approval covers the architectural direction; technical validation items listed in §9 and in the §11.1 "Validation still pending" column are **not** completed by this approval.

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| D1 | One backend project with API and worker entrypoints | One project, two entrypoints | **Approved** |
| D3 | Org-scoped API paths `/api/v1/orgs/{org_id}/…` | As documented | **Approved** |
| D4 | Opaque sessions + email/password + optional GitHub sign-in; signup model | Self-serve org creation, invite-only joining | **Approved** |
| D6 order | First language and order | **Python first**, then TypeScript/JavaScript, Go, Java | **Approved** |
| Egress (embeddings) | Default external **embedding** egress (LLM egress default is approved as part of D8) | Disabled until explicit organization Owner consent | **Approved** |
| D9 | Indicators in MVP | Deterministic subset (M11) | **Approved** |
| D10 | Auditor access to source | None by default | **Approved** |
| D11 | CALLS edges | Defer | **Approved** |
| D12 | Fixed roles in code | As documented | **Approved** |
| D13 | Snapshot model (§3.2) | As documented | **Approved** |
| D21 | Repository-scoped RLS for the API role as defence in depth (claims corrected in §3.8.4; documented fallback) | Approved **subject to M5/M6 performance validation**; fallback (§3.8.3) if validation fails; §3.8.4 limitations unchanged | **Approved — conditional** |
| D28 | Graph edge integrity with explicit `scope_type`, identity immutability and shared package visibility rule (§3.3.3, §3.8.6, §3.8.7; revised in v0.4 and v0.5) | As documented | **Approved** |
| L1 | Accept the documented limitation: no database-enforced boundary against a compromised API process in MVP | Accepted for MVP; revisit with enterprise requirements | **Accepted** |
| D22 | Monorepo trims | As documented | **Approved** |
| D23 | Project membership management | Option A: Owner/Admin only | **Approved** |
| D24 | Three queues; graph resolution in publish gate | As documented | **Approved** |
| D26 | Withhold stored answers after access loss | As documented | **Approved** |
| Q1 | Publish snapshots before embeddings complete (lexical first) | As reflected in §3.2.4 | **Approved** |
| Q2 | Commit history window | Last 12 months, configurable | **Approved** |
| Q3 | Hard-deletion target after revocation | Within 24 hours | **Approved** |
| Q4 | Conversation retention; behaviour on member removal | 90 days; delete conversations when a member is removed | **Approved** |
| Q5 | Email provider | Choose at M2; mail catcher in development | **Approved** (provider itself still to be selected at M2) |
| Q6 | Eventual hosting target | Defer | **Approved** (deferral). **8 Dec 2026:** hosting model approved (managed PostgreSQL); provider and region still deferred (§12.3) |
| Q7 | Non-functional targets | Initial MVP targets: search p95 < 1.5 s; answer first token < 4 s; repository ≤ 2 GB / 200k files; push-to-lexically-searchable < 5 min | **Approved as initial targets** (not yet measured) |
| Q8 | Platform-operator access to tenant data | None by default; audited break-glass | **Approved** |
| Q9 | Where query-time embeddings run | API calls the provider abstraction; in development the API process loads the same small in-process model lazily (no extra service) | **Approved** |

**Conditions that remain in force:** D21 is conditional on M5/M6 performance validation. External LLM egress (D8) and external embedding egress remain disabled until explicit organization Owner consent. All other documented security constraints and limitations (including §3.8.4 and L1) are unchanged.

**Approved after v0.5 (recorded in v0.6):**

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| D14 | Job state | PostgreSQL source of truth; generation-fenced worker-lease protocol (§2.8.1) | **Approved** |
| D14 clock rule | Lease-expiry check | Locks in fixed order (job, then repository); final verification after both locks; `lease_expires_at > clock_timestamp()`; `clock_timestamp()` for all lease arithmetic; concurrency tests (§2.8.1) | **Approved** |
| D16 | Search fusion | Weighted RRF with deterministic exact-match protection; parameters from M6 | **Approved** |
| D19 | UI/authorization boundary | Next.js UI only; FastAPI sole authorization authority; guardrails | **Approved** |
| D20 | Primary keys | Application-generated UUIDv7; native `uuid`; ordering by `(created_at, id)` | **Approved** |
| D25 core | GitHub tokens | Per-job, repository-scoped, read-only, memory-only, never persisted, revoked at end | **Approved** — part of D2's conditions |
| D25 refinements | GitHub credentials | In-job token refresh; credential model (App private key, App JWT, discovery token, sync token; API never mints installation tokens) (§5.4.0) | **Approved** |
| D29 | PR-number input | Deferred to Release 2; file/symbol input retained (deviation from spec §4.6) | **Approved** |
| D30 | Creator-lead rule | Eng Lead creator automatically becomes project lead; no other permissions granted by this rule | **Approved** |
| Q9 packaging | Embedding packaging | `local-embeddings` also in the API image when in-process query embedding is configured; model version check; single API process in development (§4.7) | **Approved** |
| Register rule | Decision dependencies | Approved decisions may not depend on Proposed decisions; dependency notes in §11.1 | **Approved** |
| D31 | Audit atomicity | Same-transaction audit for state changes; fail-closed audited reads (§5.6) | **Approved** |
| D32 | Forwarding layer | Trusted-proxy IP handling and SSE implementation plan (§2.7.1) | **Approved** (client-IP part amended by D32-A1 in v1.1, §12.2) |
| D33 | RBAC Gap A | "Own projects" = `eng_lead` **and** project `lead` (A2); Eng Lead usage limited to own usage (U2); no Eng Lead member management (D23 option A) | **Approved** |
| D34 | RBAC Gap B | Per-method project endpoint permissions; Auditor metadata/source boundary; Auditor health views per C1 (§5.2, §6.2) | **Approved** |

**Approved after v0.6 (recorded in v0.7):**

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| A (D14 correction) | Heartbeat expiry | `lease_expires_at > clock_timestamp()` in the heartbeat; interval ≤ one third of the lease; heartbeat on a separate connection with bounded timeouts; concurrency tests (§2.8.1) | **Approved** |
| B (D14 correction) | Fenced writes and side-effect safety | B1–B4; per-job-type rules; revocation/deselection transaction; selection and discovery guards; strict write-transaction duration and database timeouts; accurate two-phase usage accounting with `provider_call_id`; consistent `deletion_pending` handling; new columns `repositories.deletion_pending`, `repositories.metadata_observed_at`, `file_versions.last_touched_at`; lifecycle and GC race tests (§2.8.2–§2.8.3) | **Approved** |
| C (D35) | Ingestion job scope | Four-job-type matrix and schema; revised R4; schema-guard validation; `embedding_models` access rules (§3.3.4, §3.8, §3.1) | **Approved** |
| D (K1) | Auditor catalog | Empty catalog and 404 on repository detail for Auditors without repository access; access review and C1 unchanged; no permission expansion | **Approved** |
| E (D36) | Discovery reconciliation | Revocation only from a successfully completed, complete listing; explicit `IS NULL` observed-at handling; non-atomic pagination documented; fail closed | **Approved** |
| F (D37) | Webhook processing | Idempotent worker task; `installation_routes` with strict privileges and lifecycle; HMAC, delivery-ID idempotency, unknown-mapping handling; GitHub-initiated revocation after queue latency; admin disconnect immediate | **Approved** |

**Approved after v0.7 (recorded in v0.8):**

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| D38 | Management-purpose authorization | Separate, non-inheriting `eeip_lifecycle` role with no content grants, column-limited lifecycle grants, command-specific restrictive policies on `app.repo_management_ids`, guard trigger; Owner/Admin-only derivation; synchronous admin revocation/deselection in every lifecycle state; content authorization unchanged (§3.8.3.1) | **Approved** |

**Approved after v0.8 (recorded in v0.9):**

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| D38 C1–C8 | Corrections to D38 | PostgreSQL ≥ 16 (version open at the time; PostgreSQL 18 selected 8 Dec 2026 — P-4); `current_user` no-op clause; per-revocation-event deletion key; silent-filter safeguards; `SECURITY INVOKER` trigger; column defaults; no `RETURNING`; runtime checks; login-role and pool rules (§3.8.3.1, §3.1) | **Approved** |
| D39 | Durable sync requests | Generation counters; target chosen after claim; `handled` = materialized; follow-up sync; three-state health view (§2.8.1–§2.8.3, §6.2) | **Approved** |
| D40 | Cross-tenant reconcilers | Maintenance discovery + per-organization worker execution; frozen candidate-list cycles with MVCC population boundary; advisory-lock allocation; `eeip_scheduler` connection model (§2.8.4, §3.1) | **Approved** |
| G1 | D14 amendment | Celery messages carry `(organization_id, job_id)`; broker trust boundary; re-validation under organization RLS (§2.8.1, §2.8.5) | **Approved** |

### 12.2 Approved after v0.9 (recorded in v1.0, 24 Nov 2026)

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| A1 | D37 webhook reliability | W-1, W-2r, W-3, W-4, W-5, W-6, W-7 (§4.1.1, §3.3.4, §3.1) | **Approved** |
| A2 | Operator replay | W-12r: `eeip_operator`, per-person non-inheriting logins, triggers, `operator_audit_events` (§4.1.2) | **Approved** |
| A3 | Routing invariant and cleanup | W-13r, W-13c (§3.3.4) | **Approved** |
| A4 | Webhooks as hints | W-9r2, W-11r, W-14r2, W-15r, S-1 (§2.8.6, §5.3.1, §5.4.0) | **Approved** |
| A5 | Discovery amendment | W-10r — amends D36 (§2.8.2) | **Approved** |
| A6 | Unverified-hold reconciler | R8r (§2.8.4); depends on D35-A1 | **Approved** |
| A7 | Job protocol | D35-A1 (amends D35), D14-A2 (amends D14) (§2.8, §2.8.1, §3.3.4) | **Approved** |
| A8 | Privilege and policy baseline | PN-1, PN-3a (§3.1.1, §3.8.7) | **Approved** |
| A9 | Revocation semantics | RL-1 to RL-5, design definitions only (§5.3.7) | **Approved** |
| A10 | OD-4 repository assignments after revocation | — | **Deferred** — decision before M3 (§12.3) |
| P-8 | Documentation authorization | Produce v1.0 with A1–A9 and documentation changes B1–B5 (X-1, X-5 to X-9 / OD-12, OD-1 criteria; superseded proposals recorded; deferred-section stubs §5.9, §5.10; register, approvals and change log) | **Approved** |

**Status:** D1–D40 and G1 remain approved; the only changes to approved decisions are the explicitly approved amendments A1–A9 (D14-A2, D35-A1, the D36 amendment A5 and the D37 amendments A1–A4). Technical validation (§9) and every milestone, including M1, have **not** started; approval does not mean validation or implementation is complete.

**Baseline acceptance (24 Nov 2026):** v1.0 is **accepted as the frozen architecture baseline** for EEIP, and the architecture-review phase is closed. Later changes to architecture decisions require an explicit, recorded amendment. The acceptance does **not** decide **OD-4** or **DD-1** — both remain deferred until their M3 deadlines (§12.3), and the DD-1a and DD-1b recovery options remain pending alternatives, neither implemented. It does not grant the pre-M1 authorizations P-7, P-5 or PG-2 (§12.4), and it does not start technical validation or M1.

**Approved after v1.0 (recorded in v1.1, 27 Nov 2026)** — recorded against the frozen baseline; the v1.0 text of D32 is preserved in §11.2:

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| D32-A1 | Trusted ingress for the client IP (amends D32) | EEIP-operated nginx ingress as the client-IP trust anchor; high-entropy ingress marker; Next.js marker-gated header hygiene; FastAPI trusts only the Next.js address; network isolation; six M1 containers; tests IP-1 to IP-13 (§2.5, §2.7.1, §7, §11.2) | **Approved** |
| P-6 | Dependency pins | SQLAlchemy 2.0.58; OpenTelemetry SDK 1.45.2 and instrumentation 0.66b2; HTTPX 0.28.1 in production **and tests** (no HTTPX2; the Starlette test-client deprecation warning is accepted); TypeScript 5.9.3; openapi-typescript 7.13.0; Valkey 9.2.1 — `docs/TECH_DECISIONS.md` §1. Other versions tested in the same set are recorded in §1.2 there, pending confirmation as pins *(status 8 Dec 2026: confirmed on 27 Nov 2026 as provisional M1 development and CI pins, together with the Tailwind PostCSS integration, the pnpm build-script policy and the testcontainers reaper workaround — `docs/TECH_DECISIONS.md` §1.3–§1.6; the M1 dependency baseline is complete)* | **Approved** (not an architecture decision; recorded here for traceability) |

**Approved after v1.1 (recorded 8 Dec 2026)** — status records only; no architecture decision of v1.0 or v1.1 is changed:

| # | Decision | Approved outcome | Status |
|---|---|---|---|
| P-4 | Final PostgreSQL major version | **PostgreSQL 18**. Justification, rejected alternatives (16, 17, 19, self-hosting) and evidence E13 in `docs/TECH_DECISIONS.md` §1.7 | **Approved** (8 Dec 2026) |
| P-5 | Local development baseline | PostgreSQL 18.7 with pgvector 0.8.7, retained as the **final** local baseline | **Approved** (8 Dec 2026) |
| PG-2 (revised) | CI PostgreSQL versions | Primary: PostgreSQL 18.7 / pgvector 0.8.7. Minimum managed-extension compatibility baseline: PostgreSQL 18 / pgvector 0.8.1, replacing the 16.16 floor approved on 26 Nov 2026. PostgreSQL 16 deployment compatibility is not required | **Approved** (8 Dec 2026) |
| Q6 (partial) | Hosting model | **Managed PostgreSQL.** The concrete cloud provider and region remain **deferred** to the shared-deployment stage (existing deadline, §12.3) and must offer PostgreSQL 18 with pgvector ≥ 0.8.1 | **Approved** (8 Dec 2026); provider and region **Deferred** |

### 12.3 Deferred decisions and deadlines

| ID | Decision | Deadline | Why it is safe to defer until then |
|---|---|---|---|
| **DD-1** | Initial discovery hand-off after the install callback: durable request plus worker materialization (recommended mechanism in §3.3.4); recovery option DD-1a (R9 with D40 infrastructure in M3) or DD-1b (interim admin-triggered re-enqueue at M3, R9 in M4) | **Before M3 (M3 prerequisite)** | Installations and discovery first exist in M3; a lost initial discovery cannot expose content (no repository rows exist yet) |
| **OD-4** | Repository-assignment behaviour after revocation: Option A (remove assignments) or Option B (preserve as dormant; restore only with server-side Owner/Admin confirmation). v1.0 implements neither; assignments persist as in v0.9 (§8.2) and the D38 grant list is unchanged | **Before M3** | Repository revocation first exists in M3; until then no repository can be revoked or re-selected |
| OD-8 | Email provider (Q5) | M2 | Needed only for invitations and account flows in M2 |
| OD-7 | Lease, timeout, `Δ_confirm`, backoff, maximum attempts, unrouted window, replay window, retention and `:verify_grace` values (ratios fixed) | M4 (webhook values before their first use in M3 tests) | Correctness does not depend on the values; they are tuned with measurements |
| OD-5 | Commit-history consistency (history visible ahead of the published snapshot) | M4 | Consistency, not security |
| — | Dedicated queue for `process_webhook` if measured latency is unacceptable (D24 unchanged) | After M4 measurement | Holds already block reads at TX-C1; latency is measured first |
| RL thresholds | T2−T0 threshold, Δ_req (M4); Δ_sse (M7) | M4 / M7 | Definitions approved (A9); numbers need measurements |
| OD-10 | D21 performance condition | M5 / M6 | Content queries and vectors start then |
| OD-3 | Embedding-model scope: global `embedding_models.is_active` vs per-organization `org_ai_settings.default_embedding_model` (open inconsistency) | Before M6, and before any hosted embedding | Embeddings start in M6; egress stays off until Owner consent |
| OD-9 | Q7 measurement plan | M6 / M7 / M12 | Targets approved as initial; measured when features exist |
| P-4 | Final PostgreSQL major version (v1.1: P-6 version pins were approved on 27 Nov 2026 and removed from this row) | **Decided 8 Dec 2026: PostgreSQL 18** (§12.2; `docs/TECH_DECISIONS.md` §1.7). No longer deferred; row kept for history | — |
| Q6 and provider checks | **Concrete** hosting provider and region (the hosting **model** — managed PostgreSQL — was approved 8 Dec 2026, §12.2); provider-dependent checks (§9.7); operator-credential broker. **Constraint:** the provider must offer PostgreSQL 18 with pgvector ≥ 0.8.1, `pg_trgm` and `citext` (P-4) | Before any shared deployment (M12 at the latest) | Local development uses no customer data; until the broker exists, per-person operator logins are provisioned by the interim local/CI procedure in §4.1.2, which keeps the per-person identity and audit requirements |
| §5.9, §5.10 | Backup/restore/DR; break-glass mechanism | Before any shared, staging or production deployment (M12 at the latest) | Required outcomes recorded; local MVP development uses public or synthetic data only |

### 12.4 Pending authorizations (not architecture approval)

| ID | Authorization | Status |
|---|---|---|
| P-7 | Run the §9.1 "before M1" spikes in the session scratchpad, outside the project tree | **Completed** (authorized and run 26 Nov 2026; follow-up checks 27 Nov 2026; results in `docs/TECH_DECISIONS.md`) |
| P-5 | M1 may use a locally validated PostgreSQL ≥ 16 as "provisional — local only"; Q6 stays deferred | **Authorized** (26 Nov 2026): **PostgreSQL 18.7 with pgvector 0.8.7**, provisional and local-only. **8 Dec 2026:** retained as the **final local development baseline** after P-4 selected PostgreSQL 18 |
| PG-2 | CI runs migrations and tests against the floor version (16) and the provisional version | **Authorized** (26 Nov 2026): CI compatibility testing against **PostgreSQL 16.16** (floor) and **18.x** (provisional). **Revised 8 Dec 2026:** primary CI baseline **PostgreSQL 18.7 / pgvector 0.8.7**; the 16.16 floor is **replaced** by **PostgreSQL 18 / pgvector 0.8.1** as the minimum managed-extension compatibility baseline; PostgreSQL 16 deployment compatibility is not a requirement (`docs/TECH_DECISIONS.md` §1.1) |
| P-6 | Dependency pins | **Approved** (27 Nov 2026) — `docs/TECH_DECISIONS.md` |
| — | Starting M1 | **Not yet authorized** — separate authorization required |

### 12.5 Superseded proposals (must not be applied)

| Superseded | Replaced by |
|---|---|
| Ordering by `received_at` for webhook metadata (round-2 W-8) and the `attempts > 1` / `replay_count > 0` late-event heuristic | Hint-and-verify model (A4) and pull-observation stamping (A5) |
| `repositories.access_hold_since` (time-based hold) | Hold generations and ledger (W-14r2) |
| Compensating discovery enqueued inline by TX-D | Durable `compensation_state` and TX-H (W-2r) |
| TX-H placing holds before upserting the discover job | Job → repository → ledger lock order (W-2r) |
| `ON DELETE RESTRICT DEFERRABLE` route FK | Deferrable `NO ACTION` FK with organization binding (W-13r) |
| Verification via `GET /repositories/{repository_id}` or a repository-level 404 | Documented endpoints and token-mint classification (W-15r) |
| R8 `discover` jobs with `mode = 'verify_holds'` | D35-A1 shared statement; every discover job verifies held repositories (R8r) |
| Statement that `eeip_worker` already has table-level UPDATE | PN-1 intent vs actual privileges (§3.1.1) |
| v0.9 D36 direct revocation on listing absence | Hold plus verification (A5) |

### 12.6 Optional enhancements — out of scope for v1.0

Not approved and not included: W-4b (audit dedupe unique index), W-13b (R7 integrity reconciler), PN-2 (worker status-transition trigger), PN-3b (positive `current_user` prefix on maintenance policies), periodic discovery as a backstop, a dedicated webhook queue (see §12.3), a second approver for operator replay.

### 12.7 Open items (not decided; recorded so they are not assumed resolved)

Items resolved by D38 (admin revocation scope) and D39 (sync-job creation outside `app.repo_ids`) were removed from this list in v1.0 (X-5); see their records in §11.2.

| Item | Status |
|---|---|
| Repository-assignment behaviour after revocation | Deferred decision **OD-4**, before M3 (§12.3) |
| Embedding-model scope inconsistency | Deferred decision **OD-3**, before M6 (§12.3) |
| **PostgreSQL major version** | **Closed 8 Dec 2026: PostgreSQL 18** (P-4, §12.2). Previously: open, ≥ 16 required (D38 C1), selection criteria recorded (§9), P-4 after the spike |
| **Runtime verification of PostgreSQL behaviour not settled by documentation** (D38 C7, D40, v1.0 amendments) | Open: §9.3 and §9.4 |
| **GitHub semantics assumed by W-15r** (token-mint 422/403/404, token-response `repositories` field, 301 behaviour) | Open: live API validation before M3 (§9.3) |
| **Initial discovery hand-off after the install callback** | **M3 prerequisite decision DD-1 (pending)** — durable request in the installation transaction, worker materialization through the unchanged D35-A1 statement, recovery by DD-1a (R9 reconciler with D40 infrastructure moved to M3, recommended) or DD-1b (interim admin-triggered re-enqueue, R9 in M4) (§3.3.4) |

---

## 13. Assumptions

1. GitHub (cloud) is the only source-control system in MVP; GitHub Enterprise Server is out of scope.
2. Only the default branch of each selected repository is indexed.
3. Customers accept a GitHub App with read-only Metadata and Contents permissions and are advised to install it on selected repositories.
4. Initial scale: up to ~500 engineers, ~1,000 repositories, a few million chunks per large tenant.
5. Local development uses Docker Compose with six containers from M1 (v1.1: the ingress added by D32-A1) and seven from M3, when `beat` is added for the webhook-delivery sweep; no Kubernetes before MVP.
6. One developer working with an AI assistant.
7. Sample and evaluation repositories are public or synthetic; no customer code is used in development.
8. External LLM and embedding use is opt-in per organization; a fully local mode must work end to end, possibly with lower quality.
9. English-only UI in MVP.
10. No billing beyond usage tracking and budgets.
11. Repository content, commit messages and documentation are always untrusted.
12. Developer machines can run an in-process embedding model on CPU for the sample repositories (to be confirmed in M6).
13. All package versions, API capabilities and prices are unverified until §9 is completed.

---

## 14. Glossary

| Term | Meaning |
|---|---|
| Snapshot | One indexing build of a repository at a commit (`index_snapshots`); the published one is the active snapshot |
| Publish gate | Conditions a snapshot must meet before it becomes active (§3.2.3) |
| Enrichment | Post-publish work (embeddings) that does not block freshness |
| File version | A `(repository, path, blob_sha)` tuple; content-addressed unit of indexing |
| Chunk | A citable, line-ranged piece of a file version |
| Evidence | A chunk or edge evidence supplied to the model with a source ID |
| Citation | `repository@commit_sha:path#Lstart-Lend` plus blob SHA, validated against supplied evidence |
| Embedding coverage | Share of active chunks embedded with the active model |
| Verified edge | Graph edge from deterministic static analysis or authoritative metadata |
| Heuristic | Signal or edge derived from conventions or inference; never presented as fact |
| Egress | Sending customer content to an external provider |
| Access review | Report of who can access each repository and why |
| RRF | Reciprocal Rank Fusion |
| RLS | PostgreSQL Row-Level Security |
| ADR | Architecture Decision Record |
| Hint (v1.0) | A GitHub signal (webhook payload or listing absence) that may trigger an access hold and verification but is never applied as access state |
| Pull observation (v1.0) | A read of current GitHub state started by EEIP (listing, verification read, metadata fetch); its database start time orders observations |
| Access hold (v1.0) | A non-destructive block on reading a repository, `hold_generation > hold_resolved_generation`; released or resolved only by a guarded verification (§2.8.6) |
| Hold generation (v1.0) | Monotonic per-repository counter incremented once per hold source; a verification may resolve only the generation it captured |
| Claim generation (v1.0) | Fencing token on a webhook delivery, incremented by every claim (§4.1.1) |
| Compensation (v1.0) | Durable follow-up for a failed revocation-type delivery: holds plus a discovery request (TX-H) |

---

*End of document. v1.0 was accepted as the frozen architecture baseline on 24 Nov 2026; v1.1 records the approved amendment D32-A1 (27 Nov 2026). The pre-M1 validation (P-7) is complete and P-5, PG-2 and P-6 are approved; Milestone 1 begins only after its separate authorization.*
