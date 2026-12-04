# Technical Plan Template (`tasks/plan.md`)

Use this template when authoring `tasks/plan.md` during Phase 2 of `design-and-tasks`. Keep all contracts concrete and verified against real files in the repository.

```markdown
# Technical Plan: [Feature / Change Name]

- **Spec:** `spec/[SPEC-file].md` (or `spec/changes/[change-slug]/spec.md`)
- **Capability / Module:** [e.g., `identity` or `N/A (single-capability)`]
- **Status:** draft
- **Ask-First Actions Flagged:** [e.g., New DB migration `0012_add_sessions.sql`, new dependency `argon2` — or `None`]

---

## 1. Components & Dependency Graph

Describe each layer/component and draw a one-way dependency graph (no cycles):

```text
[UI Form / Client] ──→ [API Route / Controller] ──→ [Domain Service] ──→ [Repository / DB]
                                                          │
                                                          └──→ [External Provider / Queue]
```

- **Build Order (Sequential Dependencies):**
  1. [Layer/component 1 — e.g., DB schema & repository]
  2. [Layer/component 2 — e.g., Domain validator & service]
  3. [Layer/component 3 — e.g., API endpoint & integration tests]
  4. [Layer/component 4 — e.g., UI component & E2E tests]
- **Parallelizable Slices (`[P]`):** [Identify slices touching disjoint files that can run concurrently after foundational contracts land.]

## 2. Vertical Slicing Strategy

List the end-to-end slices (each slice delivers observable behavior + paired tests):

- **Slice 1 (`[US1]`):** [e.g., Schema + core domain logic + unit tests]
- **Slice 2 (`[US2]`):** [e.g., HTTP endpoint + middleware + integration tests]
- **Slice 3 (`[US3]`):** [e.g., UI state wiring + form validation + E2E test]

## 3. Files to Create / Modify

| File | Action | Single Responsibility | Slice |
|---|---|---|---|
| `src/...` | Create / Modify | [Exact responsibility] | `T001` |
| `tests/...` | Create / Modify | [Happy path + `EC-*` tests] | `T001` |

## 4. Data Model, API & UI Contracts

### Data Model / Migrations
- [Tables, columns, indexes, constraints, or state transitions. Note rollback/backward-compatibility behavior.]

### API / Interface Contracts
- **Endpoint / Function:** `[METHOD /path]` or `[functionSignature(args) -> Result]`
- **Request / Input Schema:** [Exact fields, types, max lengths, normalization rules]
- **Success Response:** `200 OK` / `201 Created` -> `{ ... }`
- **Error Responses:**
  - `400 Bad Request` -> validation error shape (no stack traces)
  - `401 Unauthorized` -> generic credential/session error (no user enumeration)
  - `403 Forbidden` -> failed AuthZ / RLS check
  - `409 Conflict` -> duplicate/idempotency/state conflict
  - `429 Too Many Requests` -> rate-limit payload + `Retry-After`
  - `500 Internal Server Error` -> safe opaque error + correlation ID

### UI States (if applicable)
- `idle` -> `submitting` (button disabled, double-submit guarded) -> `validation_error` | `server_error` | `empty` | `success`

## 5. Constitution & 5-Pillar Safeguards

- **Constitution Alignment:** [Reference `.specify/constitution.md` invariants satisfied, or `N/A`]
- **Input & Boundaries:** [Strict schema validation, max bounds, mass-assignment stripping]
- **Auth & Least Privilege:** [AuthN/AuthZ/RLS evaluated before domain logic; parameterized queries]
- **Concurrency & State:** [DB transactions/row locks for TOCTOU, optimistic locking, lock ordering]
- **Idempotency & Failure Modes:** [`Idempotency-Key` / retry caps / timeouts / safe rollbacks]
- **Observability:** [Structured error logs, correlation IDs, redacted PII/secrets]

## 6. Risks & Mitigations

| Risk | Impact | Concrete Mitigation |
|---|---|---|
| [e.g., Race condition on concurrent token refresh] | [Duplicate sessions / 500] | [Wrap check-and-rotate in serializable/row-locked transaction] |
| [e.g., Timing/enumeration leak on login error] | [Account discovery] | [Constant-time verify + generic `401` message for unknown email & bad password] |

## 7. Test Traceability Matrix

Every `REQ-*`, `AC-*`, and `EC-*` from the active spec MUST appear here:

| Spec ID | Type | Test Level | Test File | Scenario Covered | Task |
|---|---|---|---|---|---|
| `REQ-1` / `AC-1` | Happy Path | Integration | `tests/integration/...` | [Exact expected outcome] | `T002` |
| `EC-1` | Input Boundary | Unit | `tests/unit/...` | [Whitespace/empty/max-length handling] | `T001` |
| `EC-2` | Security / Auth | Integration | `tests/integration/...` | [Unauthorized / enumeration / RLS check] | `T002` |
| `EC-3` | Concurrency / Rate | Integration | `tests/integration/...` | [Double-submit / 429 Retry-After] | `T002` |

## 8. Verification Checkpoints

- **Checkpoint 1 (after core schema & domain tasks):** `[exact test command from AGENTS.md]`
- **Checkpoint 2 (after API/UI integration tasks):** `[exact full test + typecheck + lint + build commands]`
```
