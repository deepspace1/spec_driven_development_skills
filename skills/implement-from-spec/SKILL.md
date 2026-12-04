---
name: implement-from-spec
description: >-
  Implements an approved specification and task list incrementally, one task at a time, with
  real production logic, explicit error handling, and automated tests covering both happy paths
  and every documented edge case. Use this skill AFTER the human approves tasks/plan.md and
  tasks/todo.md from plan-and-break-tasks, or when resuming implementation of an active spec.
---

# Implement From Spec

## Overview

Execute `tasks/todo.md` strictly one task at a time against `tasks/plan.md` and `spec/`. Keep context focused by loading only the active spec section, current task, and directly relevant source files. Write real tests—covering happy paths and every `EC-*` edge case—and verify each task before moving to the next.

## When to Use

- After the human explicitly approves `tasks/plan.md` and `tasks/todo.md`
- When resuming an in-progress feature where tasks remain unchecked in `tasks/todo.md`
- When implementing an approved delta spec (`spec/SPEC-<change>.md`)

**When NOT to use:** Before a spec (`write-feature-spec`) and plan/tasks (`plan-and-break-tasks`) have been written and approved.

## The Incremental Implementation Workflow

```text
PRE-FLIGHT ──→ LOAD TASK CONTEXT ──→ WRITE TESTS & CODE ──→ VERIFY TASK ──→ NEXT TASK
                                            │
                                   (If design diverges)
                                            ▼
                                UPDATE SPEC / PLAN FIRST
```

### Step 1: Pre-Flight Check

Before editing any application file:

1. Verify `AGENTS.md` (if present), the active spec in `spec/`, `tasks/plan.md`, and `tasks/todo.md` exist and were approved.
   - **If missing:** Stop immediately. Tell the user which phase is missing (`write-feature-spec` or `plan-and-break-tasks`) and do not improvise code.
2. Check `AGENTS.md` **Ask first** rules (e.g., installing new dependencies, schema migrations, auth changes) and confirm any unapproved gated actions.
3. Check that the working tree is clean or understand current local edits before starting.

### Step 2: Context-Engineered Execution (One Task at a Time)

Do **not** dump the whole repository into memory or try to code 5 tasks in one blast. For the next unchecked task in `tasks/todo.md`:

1. Load only:
   - The active task from `tasks/todo.md`
   - The relevant contracts/files in `tasks/plan.md`
   - The matching requirements, `EC-*` edge cases, and `AC-*` criteria in `spec/`
   - The source/test files listed in the task
2. Write tests **first or alongside** the implementation (TDD where practical):
   - Start with the failing behavioral tests for the task's happy path and mapped `EC-*` edge cases.
   - Implement the clean, modular production code needed to make them pass.
   - Handle all errors explicitly — never swallow exceptions (`catch {}`), hardcode secrets, return dummy placeholders, or leave `TODO` stubs for edge cases.

### Step 3: Reality Divergence Rule (No Silent Drift)

If real code reveals an unexpected constraint that conflicts with `tasks/plan.md` or `spec/`:

- **Minor internal adjustment** (helper function split, private naming): update `tasks/plan.md` briefly and proceed.
- **Contract, dependency, scope, or requirement change** (different API shape, new package, missing edge case): **pause implementation**, update `spec/` / `tasks/plan.md` first (or park new ideas under `Out of Scope (Deferred)`), and get human sign-off before coding the change.

### Step 4: Verify Before Checking Off

After finishing the task's code and tests:

1. Run the task's `Verify:` command (and any relevant typecheck/lint checks).
2. Confirm all targeted tests pass genuinely — never weaken assertions, skip failing tests, or mock away the core behavior under test.
3. Mark `- [x]` on that task in `tasks/todo.md` only after verification passes.
4. Proceed to the next unchecked task, or stop at any Verification Checkpoint defined in `tasks/plan.md` to run broader integration/suite checks.

### Step 5: Hand Off to `verify-spec-done`

Once every task in `tasks/todo.md` is `[x]`:

1. Update the active spec's `Status:` to `implemented` (unless it is a delta spec, which becomes `implemented` after verification and fold-back).
2. Run `verify-spec-done` to perform a fresh end-to-end audit across the full suite, typecheck, linter, build, and every `AC-*` / `EC-*`.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll implement all tasks first and run tests at the very end" | Stacking untested tasks compounds bugs and makes debugging 10x harder. Verify each task before checking it off. |
| "I'll skip this edge case for now and fix it later" | "Later" never happens. Every `EC-*` in the spec is a requirement; handle and test it in its slice. |
| "I'll just mock the service/validator to make the test pass" | Mocking the unit under test proves nothing. Test real logic and real error paths. |
| "This extra idea is cool, I'll slip it in while I'm in this file" | Unrequested scope breaks V1 timelines and creates untested code. Park it under `Out of Scope (Deferred)` in the spec. |
| "The plan didn't quite fit, so I changed the API silently" | Silent spec drift destroys trust in `spec/`. Update the spec/plan first when reality diverges. |

## Red Flags

- Editing source files without an approved `spec/` + `tasks/plan.md` + `tasks/todo.md`
- Checking off `[x]` in `tasks/todo.md` before running the `Verify:` command
- Writing tests that only check the happy path while ignoring `EC-*` edge cases
- Weakening or deleting an existing failing test to make a run look green
- Silently implementing features or dependencies not in `tasks/plan.md`
- Leaving stubbed `TODO` error handlers or swallowed exceptions in production code

## Verification

Before invoking `verify-spec-done`, confirm:

- [ ] Every task in `tasks/todo.md` is implemented in order and marked `[x]` after running its `Verify:` command
- [ ] Automated tests exist for every happy path and every `EC-*` edge case mapped in `tasks/plan.md`
- [ ] No unapproved scope was added; any mid-build ideas were parked in `Out of Scope (Deferred)`
- [ ] Any design adjustments made during coding were updated in `tasks/plan.md` / `spec/`
- [ ] Ready to run `verify-spec-done` for fresh full-suite verification
