# TDD, Edge-Case Testing & No-Silent-Drift Guide

Reference guide for `implement-spec` when executing `tasks/todo.md`.

---

## 1. Red -> Verify Fail -> Green -> Refactor Mechanics

| Stage | Required Action | Failure Mode Prevented |
|---|---|---|
| **Red** | Write failing tests from `Spec Slice` (`AC-*`, `EC-*`) and `Plan Slice` contracts *before* editing production files. | Tests written to fit buggy implementation code. |
| **Verify Fail** | Run `Verify:` command and verify the exact failure message (missing function, wrong return value, missing `401`/`429`). | False-green tests that never exercised the new code path. |
| **Green** | Write the smallest clean implementation satisfying the contract and all `EC-*` guards. | Over-engineered code or unrequested scope. |
| **Refactor** | Extract helpers, deduplicate logic, sharpen types, and re-run `Verify:` to confirm green. | Accumulating tech debt across vertical slices. |

### Mocking & Test-Double Boundaries

- **NEVER mock the unit under test** (e.g., never mock your password validator inside `passwordValidator.test`, or mock your rate-limiter inside `rateLimiter.test`).
- **Use real in-process collaborators** (validators, mappers, serializers, state machines) and a real test DB / migration / transaction rollback wherever the project supports it.
- **Only fake/stub at true external boundaries** (third-party HTTP APIs, email/SMS gateways, payment webhooks, wall-clock time) using explicit contract-matching fakes—and test timeout/error responses from those boundaries (`EC-*`).

---

## 2. Mandatory `EC-*` Test Categories

Verify that each slice's tests actually exercise its mapped edge cases rather than only the happy path:

1. **Input & Validation Boundaries:** `null`/`undefined`, empty string, whitespace-only, over-max length, Unicode/RTL, invalid types, unexpected extra fields (mass-assignment stripped).
2. **AuthN / AuthZ / Security:** Unauthenticated (`401`), unauthorized / cross-tenant RLS (`403`), generic credential errors (no user enumeration), parameterized queries, no leaked stack traces or secrets in responses/logs.
3. **Concurrency & State Races:** Concurrent double-submit / duplicate `Idempotency-Key`, optimistic-lock conflict (`409`), state transition from invalid prior state.
4. **Abuse & Downstream Failures:** Rate-limit exceeded (`429` + `Retry-After`), upstream timeout/5xx mapped safely to graceful error or retry/DLQ.

---

## 3. No Silent Drift Decision Matrix

When code reality conflicts with `tasks/plan.md` or the active spec:

| Discovery Type | Example | Required Action |
|---|---|---|
| **Private internal detail** | Splitting a private helper into two functions within the same task's files | Update `tasks/plan.md` briefly and proceed. |
| **New non-contract helper file within <=5 files** | Extracting a shared parser inside the slice | Update `tasks/plan.md` File Inventory and `tasks/todo.md` `Files:`; proceed if contract unchanged. |
| **Contract, schema, or status-code change** | Endpoint needs `409 Conflict` instead of `400`, or DB needs a new unique index | **STOP coding.** Update spec + `tasks/plan.md` (flag `Ask first` if schema/API/dep), get human approval, then resume. |
| **Missing `EC-*` or requirement gap** | Discovered TOCTOU race or missing validation rule | **STOP coding.** Add `EC-*` to spec + traceability matrix in `tasks/plan.md`, get approval, write failing Red test first. |
| **Modification to an already-shipped spec** | Existing feature behavior must change beyond current spec | **STOP coding.** Route through `evolve-spec` to create a delta spec before editing production code. |
| **Nice-to-have V2 idea** | "While I'm here, let's also add remember-me tokens" | Do **not** implement. Add one line to `Out of Scope (Deferred)` in the spec and stay on the active task. |

---

## 4. Partial-Resume Protocol

When resuming an interrupted `tasks/todo.md`:

1. Read `AGENTS.md`, `tasks/plan.md`, and `tasks/todo.md` status headers.
2. Run `git status` and `git diff` to see whether uncommitted work belongs to an in-progress task.
3. Run the latest passed checkpoint or the `Verify:` command of the last `[x]` task to confirm a clean baseline.
4. Pick up at the first `- [ ] T...` task using Step 2 (Context-Engineered Task Loading) without re-reading completed unrelated files.
