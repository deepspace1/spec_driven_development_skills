# Project Constitution Template (`.specify/constitution.md`)

Use `.specify/constitution.md` ONLY for non-negotiable architectural, security, data-integrity, or operational invariants that must hold across every feature and change.

**Rule of Falsifiability:** Every invariant MUST have a concrete pass/fail audit check that `design-and-tasks` and `verify-spec` can verify objectively. Reject vague statements like *"The app must be secure and fast."*

```markdown
# Project Constitution — [Project Name]

Version: 1.0
Status: active
Applies to: All specs (`spec/`), plans (`tasks/`), and code changes.

## 1. Security & Access Control
- **INV-SEC-1 (AuthZ Before Logic):** Every non-public endpoint MUST authenticate the caller and authorize resource ownership/role before executing business logic or DB mutations.
  - *Audit check:* Route handlers call auth/policy middleware prior to service/DB calls; verified by integration tests for `401` (unauthenticated) and `403` (unauthorized).
- **INV-SEC-2 (No Secret or PII Leakage):** Secrets, tokens, passwords, and raw PII MUST never appear in source code, error responses, or structured logs.
  - *Audit check:* Secret scanner passes (`0` findings); log/error serialization tests verify redaction.

## 2. Data Integrity & Migrations
- **INV-DATA-1 (Tenant Isolation):** [Optional for multi-tenant apps] Every tenant-owned query and mutation MUST scope by `tenant_id` derived from the verified session/token, never from client body/query params.
  - *Audit check:* Static/test check confirms cross-tenant ID access returns `403`/`404`.
- **INV-DATA-2 (Safe Schema Evolution):** Schema migrations MUST be forward-compatible and include an explicit rollback or safe-deprecate path.
  - *Audit check:* Migration scripts reviewed in `tasks/plan.md` before execution.

## 3. Architecture & Dependency Boundaries
- **INV-ARCH-1 (Acyclic Module Boundaries):** Domain modules MUST depend only on declared dependencies in `spec/capability-map.md` (or `AGENTS.md`); UI/HTTP layers must not bypass service/domain validation.
  - *Audit check:* Import graph / lint boundary check passes with zero disallowed cross-module imports.

## 4. Reliability & Observability
- **INV-OPS-1 (Idempotent Mutations & Bounded External Calls):** External network calls MUST set explicit timeouts; state-changing retryable endpoints MUST enforce idempotency keys or atomic DB constraints.
  - *Audit check:* Client/HTTP configs declare timeouts; retry/double-submit `EC-*` tests pass.

## Amendment Policy
Changes to `.specify/constitution.md` require explicit human approval in a dedicated review before any spec or plan may rely on the amended invariant.
```
