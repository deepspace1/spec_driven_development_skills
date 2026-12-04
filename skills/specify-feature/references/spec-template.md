# Feature Specification Template

Specs define **what** we are building and **why**. Inherit repo-wide `Tech Stack`, `Commands`, `Project Structure`, and `Code Style` from root `AGENTS.md` — do not duplicate them here.

```markdown
# Spec: [Feature or Module Name] — V1

Status: draft
Module ID: [optional kebab-case id from spec/capability-map.md, or "standalone"]
Inherits: AGENTS.md[, .specify/constitution.md]

## Objective & User Flows
- **Problem:** [1–2 sentences: what user/system problem this solves and why now.]
- **Primary Actor(s):** [Who triggers this flow.]
- **Happy Path:**
  1. [Step 1]
  2. [Step 2]
  3. [Outcome]
- **Key Failure Paths:** [Brief summary of expected rejection/fallback flows.]

## Clarifications
- **Q:** [Clarifying question asked during Phase 1]
  **A:** [Confirmed answer / chosen option]
*(Tag unresolved items inline as `[NEEDS CLARIFICATION: <question>]` — must be 0 before approval.)*

## Functional Requirements (EARS)
Write every requirement using one of the 5 EARS patterns (`Ubiquitous`, `WHEN`, `WHILE`, `WHERE`, `IF...THEN`):

- **REQ-1:** WHEN [event/trigger], the [system] shall [observable response].
- **REQ-2:** The [system] shall [ubiquitous behavior / invariant].
- **REQ-3:** WHILE [precondition/state], the [system] shall [behavior].
- **REQ-4:** IF [unwanted condition], THEN the [system] shall [mitigation / safe error].

## Edge Cases & Failure Modes
Check all 5 pillars from `references/edge-case-checklist.md`:

| ID | Pillar | Scenario | Expected Behavior | Traces To |
|---|---|---|---|---|
| EC-1 | Data Validation | [e.g., Empty, whitespace, or oversized payload] | [e.g., Reject with 400 + field error; trim/normalize where safe] | REQ-1 |
| EC-2 | Security & AuthZ | [e.g., Missing session or cross-tenant resource ID] | [e.g., Return 401/403 before business logic; no enumeration] | REQ-2 |
| EC-3 | Concurrency & State | [e.g., Parallel double-submit / race on unique resource] | [e.g., Atomic DB constraint/lock; second request returns 409 or idempotent replay] | REQ-1 |
| EC-4 | Idempotency & Failure | [e.g., Downstream timeout or partial failure] | [e.g., Timeout at Xs, atomic rollback, safe 503 without stack trace] | REQ-4 |
| EC-5 | Observability | [e.g., Auth or upstream failure event] | [e.g., Emit structured JSON log with correlation_id; redact secrets/PII] | REQ-4 |

## Feature Boundaries & Non-Functional Targets
*(List ONLY feature-specific SLOs, limits, and boundary deltas beyond root `AGENTS.md`.)*
- **Performance / Scale:** [e.g., p95 endpoint latency < 200ms at 100 RPS]
- **Security / Privacy:** [e.g., Rate limit 10 req/min per IP; tokens hashed with SHA-256]
- **Boundary Deltas:**
  - *Ask first:* [e.g., Changing token TTL or adding new OAuth provider]
  - *Never:* [e.g., Logging raw credentials or bypassing tenant filter]

## Success Criteria
Measurable pass/fail conditions verifying every `REQ-*` and `EC-*`:

- **AC-1:** [Testable condition] *(verifies REQ-1)*
- **AC-2:** [Testable condition] *(verifies REQ-2)*
- **AC-3:** All edge cases `EC-1` through `EC-5` have passing automated tests *(verifies EC-1..EC-5)*.

## Out of Scope (Deferred — V2 Backlog)
- **[Deferred item 1]:** [Why deferred from V1]
- **[Deferred item 2]:** [Why deferred from V1]

## Open Questions
- [None — or list unresolved blockers. Must be empty before setting `Status: approved`.]
```
