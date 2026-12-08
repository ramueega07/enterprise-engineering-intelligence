# Architecture decision records

Records 0001–0034 are verbatim copies of the records in `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1), made at M1 as
§11.2 requires. The architecture document stays authoritative: a status change is made there first (with the
user's approval) and then copied here. The full register, including decisions without a §11.2 record, is §11.1.

New decisions use [template.md](template.md) and the next free number; they are added only after approval.

| ADR | ID | Title | Status |
|---|---|---|---|
| [0001](0001-d1-one-backend-project-with-two-entrypoints.md) | D1 | One backend project with two entrypoints | Approved · Deviation |
| [0002](0002-d2-git-ingestion-with-scoped-tokens.md) | D2 | Git ingestion with scoped tokens | Approved with conditions · Deviation |
| [0003](0003-d3-org-scoped-api-paths.md) | D3 | Org-scoped API paths | Approved · Deviation |
| [0004](0004-d5-eeip-managed-repository-permissions.md) | D5 | EEIP-managed repository permissions | Approved with conditions |
| [0005](0005-d12-fixed-roles-in-code.md) | D12 | Fixed roles in code | Approved · Deviation |
| [0006](0006-d13-snapshot-model.md) | D13 | Snapshot model | Approved · Deviation (refinement) |
| [0007](0007-d17-embedding-runtime.md) | D17 | Embedding runtime | Approved (revised) |
| [0008](0008-d21-repository-scoped-rls.md) | D21 | Repository-scoped RLS | Approved — conditional on M5/M6 performance validation |
| [0009](0009-d28-graph-edge-integrity.md) | D28 | Graph edge integrity | Approved (revised in v0.4 and v0.5) |
| [0010](0010-d8-llm-providers-for-development.md) | D8 | LLM providers for development | Approved |
| [0011](0011-d22-monorepo-trims.md) | D22 | Monorepo trims | Approved · Deviation |
| [0012](0012-d23-who-manages-project-membership.md) | D23 | Who manages project membership | Approved (option A) |
| [0013](0013-d24-queue-layout-and-graph-resolution-in-publish-gate.md) | D24 | Queue layout and graph resolution in publish gate | Approved |
| [0014](0014-d26-withholding-stored-answers-after-access-loss.md) | D26 | Withholding stored answers after access loss | Approved |
| [0015](0015-d14-job-state-and-generation-fenced-leases.md) | D14 | Job state and generation-fenced leases | Approved (clock rule approved in v0.6) |
| [0016](0016-d16-search-fusion.md) | D16 | Search fusion | Approved |
| [0017](0017-d19-ui-authorization-boundary.md) | D19 | UI/authorization boundary | Approved |
| [0018](0018-d20-primary-keys.md) | D20 | Primary keys | Approved |
| [0019](0019-d25-github-credentials.md) | D25 | GitHub credentials | Core Approved (part of D2) · Refinements Approved (v0.6) |
| [0020](0020-d29-pr-number-input-deferred.md) | D29 | PR-number input deferred | Approved · Deviation |
| [0021](0021-d30-creator-lead-rule.md) | D30 | Creator-lead rule | Approved |
| [0022](0022-d31-audit-atomicity.md) | D31 | Audit atomicity | Approved (v0.6) |
| [0023](0023-d32-trusted-proxy-ip-handling-and-sse-plan.md) | D32 | Trusted-proxy IP handling and SSE plan | Approved (v0.6) |
| [0024](0024-d32-a1-trusted-ingress-for-the-client-ip.md) | D32-A1 | Trusted ingress for the client IP | Approved (v1.1, 27 Nov 2026) |
| [0025](0025-d33-own-projects-and-eng-lead-usage.md) | D33 | "Own projects" and Eng Lead usage | Approved (v0.6) |
| [0026](0026-d34-project-endpoint-permissions-and-auditor-boundary.md) | D34 | Project endpoint permissions and Auditor boundary | Approved (v0.6) |
| [0027](0027-d14-corrections-a-and-b.md) | — | D14 corrections A and B | Approved (v0.7) |
| [0028](0028-d35-ingestion-job-scope.md) | D35 | Ingestion job scope | Approved (v0.7) |
| [0029](0029-d36-discovery-reconciliation.md) | D36 | Discovery reconciliation | Approved (v0.7) |
| [0030](0030-d38-management-purpose-authorization-for-admin-lifecycle-ope.md) | D38 | Management-purpose authorization for admin lifecycle operations | Approved (v0.8) |
| [0031](0031-d39-durable-sync-requests.md) | D39 | Durable sync requests | Approved (v0.9) |
| [0032](0032-d40-cross-tenant-reconcilers.md) | D40 | Cross-tenant reconcilers | Approved (v0.9) |
| [0033](0033-d37-webhook-processing-and-installation-routing.md) | D37 | Webhook processing and installation routing | Approved (v0.7) |
| [0034](0034-v1-0-amendments-a1-a9.md) | — | v1.0 amendments A1–A9 | Approved (24 Nov 2026) |
