---
name: implement-spec
description: >-
  Executes an approved specification, technical plan (tasks/plan.md), and task list (tasks/todo.md)
  incrementally, one task at a time, using strict Red-Green-Refactor TDD and real edge-case tests.
  Use after the human approves tasks/plan.md and tasks/todo.md from design-and-tasks, when resuming
  unchecked tasks in tasks/todo.md, or when implementing an approved brownfield delta spec. Do NOT
  use before spec and plan approval (use specify-feature or design-and-tasks first), or for final
  cross-artifact sign-off (use verify-spec).
license: MIT
compatibility: Designed for Antigravity, Claude Code, Cursor, Codex, and Gemini CLI (AgentSkills.io standard)
metadata:
  author: "Harsh Kumar"
  version: "1.0.0"
  category: "spec-driven-development"
---

# Implement Spec

## Overview

Execute `tasks/todo.md` strictly one vertical-slice task at a time against `tasks/plan.md` and the active spec (`spec/SPEC*.md` or `spec/changes/<slug>/spec.md`). Prevent context rot by loading only the active task slice and target files, enforce Red -> Verify Fail -> Green -> Refactor TDD with real happy-path and `EC-*` tests, and stop immediately if reality diverges from the approved contract.

## When to Use

- Immediately after the human approves `tasks/plan.md` and `tasks/todo.md` from `design-and-tasks`
- When resuming an in-progress feature where tasks remain `- [ ]` in `tasks/todo.md`
- When implementing an approved brownfield delta spec (`spec/changes/<change-slug>/spec.md`)

**When NOT to use:** Before spec and plan approval (`specify-feature` / `evolve-spec` / `design-and-tasks`), for unapproved scope expansion, or as a substitute for final verification (`verify-spec`).

## The Incremental TDD Workflow

```text
PRE-FLIGHT ──→ LOAD TASK SLICE ──→ RED (WRITE & VERIFY FAIL) ──→ GREEN (CODE) ──→ REFACTOR ──→ VERIFY & [x]
                                                                        │
                                                           (Contract diverges?)
                                                                        ▼
                                                     STOP: UPDATE SPEC/PLAN OR EVOLVE-SPEC
```

### Step 1: Pre-Flight & Resume Check

Before editing any source or test file:

1. Verify `AGENTS.md` (if present), `.specify/constitution.md` (if present), the active spec (`Status: approved` or `in-progress`), `tasks/plan.md` (`Status: approved`), and `tasks/todo.md` exist.
   - **If missing or unapproved:** Stop immediately. Tell the user which upstream skill (`specify-feature`, `evolve-spec`, or `design-and-tasks`) is required and write zero code.
2. Check `AGENTS.md` **Ask first** boundaries (DB migrations, new dependencies, auth/CI/public API changes) and obtain explicit sign-off before executing gated actions.
3. Inspect `git status` and `git diff` to understand the working tree. When resuming a partially completed `tasks/todo.md`, locate the first unchecked `- [ ] T...` task and confirm prior `[x]` slices have no unaddressed local regressions.

### Step 2: Context-Engineered Task Loading (One Task at a Time)

Do **not** dump the entire repository into context or batch multiple tasks together. For the single next unchecked task in `tasks/todo.md`, load **only**:

1. The active task block (`Spec Slice`, `Plan Slice`, `Acceptance`, `Verify`, `Files`)
2. The referenced contract/section in `tasks/plan.md`
3. The matching `REQ-*`, `AC-*`, and `EC-*` rows in the active spec
4. The target source and test files (5 files or fewer) listed in `Files:`

### Step 3: Strict TDD Cycle (`Red -> Verify Fail -> Green -> Refactor`)

Follow [tdd-and-drift-guide.md](./references/tdd-and-drift-guide.md) throughout execution:

1. **Red:** Write automated tests first covering the task's happy path (`AC-*`) and every mapped edge case (`EC-*`).
2. **Verify Fail:** Run the targeted test command and observe the new tests **fail for the expected missing-behavior reason** (not a syntax error or broken import). If a test passes before implementation, it is testing the wrong thing or hiding behind an existing mock—fix the test first.
3. **Green:** Write minimal, clean production code to make the tests pass. Handle every error explicitly—never swallow exceptions (`catch {}`), hardcode secrets, return dummy placeholders, or leave `TODO` stubs for `EC-*` paths. **Never mock the unit under test.**
4. **Refactor:** Remove duplication and tighten naming/types while keeping every test green.

### Step 4: No Silent Drift Rule

If real code reveals a constraint, type, or edge case that conflicts with `tasks/plan.md` or the active spec:

- **Internal implementation detail** (helper extraction, private naming, non-contract refactor): update `tasks/plan.md` briefly and proceed.
- **Contract, dependency, schema, security, or requirement change** (altered API payload/status code, new package, missing `EC-*`, changed behavior): **STOP coding immediately.** Update the spec/plan (or open a delta via `evolve-spec` if modifying a shipped spec, or park new ideas in `Out of Scope (Deferred)`), get human approval, and only then resume coding.

### Step 5: Task-Level Verification & Checkpoint Discipline

After implementing and refactoring the active task:

1. Run the task's exact `Verify:` command fresh (plus relevant typecheck/lint checks).
2. Confirm every test passes genuinely—zero skipped tests (`skip`/`xit`), zero relaxed assertions, zero mocked-out domain logic.
3. Mark `- [x]` on that task in `tasks/todo.md` **only after** `Verify:` exits 0.
4. At every `Checkpoint` banner in `tasks/todo.md` / `tasks/plan.md`, run the broader checkpoint suite before starting the next phase.

### Step 6: Hand Off to `verify-spec`

Once every task in `tasks/todo.md` is `[x]`:

1. For a main or module spec (`spec/SPEC*.md`), update `Status: implemented`. For a brownfield delta spec (`spec/changes/<slug>/spec.md`), keep its status pre-archive (`in-review` / `implemented-pending-verify`) until `verify-spec` passes and `evolve-spec` folds it back.
2. Invoke `verify-spec` for read-only cross-artifact analysis (`spec <-> plan <-> tasks <-> git diff`) and fresh full-suite verification.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll write the code first and add tests after, it's faster" | Post-hoc tests mirror your implementation bugs instead of the spec. Run Red -> Verify Fail -> Green first. |
| "I'll implement T001–T004 together and test once at the end" | Batching tasks blows up context, mixes diffs, and hides which change broke which invariant. One task at a time. |
| "I'll mock the validator/service so the unit test stays isolated" | Mocking the unit under test proves zero real behavior. Test real domain logic; only fake external third-party boundaries. |
| "The API needed an extra field/status code, so I just changed it" | Silent spec drift makes `spec/` and `tasks/plan.md` lie. Pause and update the contract before coding. |
| "This cool extra feature fits right here, I'll slip it in" | Unapproved scope delays V1 and escapes traceability. Park it under `Out of Scope (Deferred)` in the spec. |

## Red Flags

- Editing source files before `spec/` and `tasks/plan.md` are `Status: approved`
- Skipping the `Verify Fail` observation step or mocking the unit under test
- Marking `- [x]` in `tasks/todo.md` before running the exact `Verify:` command fresh
- Weakening assertions, skipping failing tests, or leaving `TODO` stubs for `EC-*` cases
- Silently altering API shapes, DB schemas, dependencies, or requirements without updating spec/plan

## Verification

Before invoking `verify-spec`, confirm:

- [ ] Every task in `tasks/todo.md` was executed in order and marked `[x]` after a fresh passing `Verify:` run
- [ ] Every task followed Red -> Verify Fail -> Green -> Refactor without mocking the unit under test
- [ ] Real automated tests exist for every happy path (`AC-*`) and edge case (`EC-*`) mapped in `tasks/plan.md`
- [ ] Any reality divergence was updated in `tasks/plan.md` / `spec/` with approval; unrequested ideas went to `Out of Scope (Deferred)`
- [ ] Ready to invoke `verify-spec` for independent cross-artifact analysis and fresh full-suite verification
