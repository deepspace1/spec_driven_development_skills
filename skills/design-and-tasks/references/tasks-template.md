# Context-Sliced Tasks Template (`tasks/todo.md`)

Use this template when authoring `tasks/todo.md` during Phase 3 of `design-and-tasks`. Every task is a self-contained vertical slice touching **5 files or fewer**, ordered strictly by technical dependency, with paired tests inside the task.

## Task Syntax Rules

- **Line format:** `- [ ] T001 [P] [US1] Concise action description (path/to/primary-file)`
  - `T001`, `T002`, ...: Sequential task IDs.
  - `[P]`: Include **only** if the task can execute in parallel with adjacent tasks (disjoint files, no unmet dependency).
  - `[US#]` or `[REQ-#]`: Links the task to its user story / capability slice.
- **File cap:** Maximum **5 files** per task (production + test files combined). Split if larger.
- **Self-contained context:** Include `Spec Slice`, `Plan Slice`, `Acceptance`, `Verify`, and `Files` so an agent executing `implement-spec` can work on one task in isolation without reading unrelated code.

---

## Template

```markdown
# Tasks: [Feature / Change Name]

- **Plan:** `tasks/plan.md`
- **Spec:** `spec/[SPEC-file].md` (or `spec/changes/[change-slug]/spec.md`)
- **Status:** ready

---

## Phase 1: Foundation & Domain Slices

- [ ] T001 [US1] Implement [schema/domain behavior] with unit & edge-case tests (`src/domain/example.ts`)
  - **Spec Slice:** `REQ-1`, `AC-1`, `EC-1` (empty/bounds validation), `EC-2` (domain error invariant)
  - **Plan Slice:** `tasks/plan.md` Section 3 & Section 4 (Data Model)
  - **Acceptance:** [Exact falsifiable behavior for happy path + `EC-1`, `EC-2`; explicit error return, no stubbed catch]
  - **Verify:** `npm test -- tests/unit/example.test.ts`
  - **Files:** `src/domain/example.ts`, `src/domain/types.ts`, `tests/unit/example.test.ts`

- [ ] T002 [P] [US1] Implement [independent helper/module] with unit tests (`src/lib/helper.ts`)
  - **Spec Slice:** `REQ-2`, `EC-3` (idempotency/rate-limit window)
  - **Plan Slice:** `tasks/plan.md` Section 4 & Section 5
  - **Acceptance:** [Exact behavior + `EC-3` boundary enforced]
  - **Verify:** `npm test -- tests/unit/helper.test.ts`
  - **Files:** `src/lib/helper.ts`, `tests/unit/helper.test.ts`

> **Checkpoint 1:** Run `[exact Checkpoint 1 command from tasks/plan.md]` before starting API/UI slices.

## Phase 2: API & Integration Slices

- [ ] T003 [US2] Add `[METHOD /route]` endpoint with AuthZ, status codes, and integration tests (`src/routes/example.ts`)
  - **Spec Slice:** `REQ-3`, `AC-2`, `EC-4` (401/403 generic error), `EC-5` (429 / downstream timeout)
  - **Plan Slice:** `tasks/plan.md` Section 4 (API Contract) & Section 7 (Traceability)
  - **Acceptance:** Returns `200` on valid payload, `400` on invalid input, `401`/`403` without leaking detail, `429` with `Retry-After`
  - **Verify:** `npm test -- tests/integration/example.route.test.ts`
  - **Files:** `src/routes/example.ts`, `src/middleware/validate.ts`, `tests/integration/example.route.test.ts`

## Phase 3: UI & End-to-End Slices (if applicable)

- [ ] T004 [US3] Wire [UI component/screen] states and E2E flow (`src/components/ExampleForm.tsx`)
  - **Spec Slice:** `REQ-4`, `AC-3`, `EC-6` (double-submit guard & accessible error banner)
  - **Plan Slice:** `tasks/plan.md` Section 4 (UI States)
  - **Acceptance:** Renders idle, pending (disabled submit), validation error, server error, and success states cleanly
  - **Verify:** `npm test -- tests/e2e/example.spec.ts`
  - **Files:** `src/components/ExampleForm.tsx`, `src/hooks/useExample.ts`, `tests/e2e/example.spec.ts`

> **Checkpoint 2:** Run `[full test + typecheck + lint + build commands from AGENTS.md]` before invoking `verify-spec`.
```
