---
name: plan-and-break-tasks
description: >-
  Turns an approved specification into a technical implementation plan (tasks/plan.md) and an
  ordered, atomic task breakdown (tasks/todo.md). Use this skill AFTER the human approves a spec
  from write-feature-spec (Phase 2 & Phase 3 of Spec-Driven Development), or whenever a complex
  approved spec needs dependency mapping, vertical slicing, API/DB/UI contracts, test mapping,
  and small <=5-file implementation tasks before coding begins.
---

# Plan and Break Tasks

## Overview

Translate an approved specification into an exact technical blueprint (`tasks/plan.md`) and a dependency-ordered checklist of small, testable tasks (`tasks/todo.md`). A good plan lets both the human and the agent see *how* the spec will actually work—data flow, file boundaries, edge-case handling, and tests—before modifying a single source file.

## When to Use

- Immediately after the human approves a spec in `spec/` (`SPEC.md`, `SPEC-<module>.md`, or `SPEC-<change>.md`)
- When breaking a multi-file change into small vertical slices that can each be tested independently
- When existing code constraints require revising the technical design before implementation

**When NOT to use:** Before a spec is written and approved (use `write-feature-spec` first), or for single-line typo fixes.

## The Gated Workflow

```text
APPROVED SPEC ──→ PHASE 2: PLAN (tasks/plan.md) ──→ PHASE 3: TASKS (tasks/todo.md) ──→ HUMAN REVIEWS
```

**Do NOT write application source code during this skill.** Your output is `tasks/plan.md` and `tasks/todo.md` (or the project's designated task tracker), followed by stopping for human approval.

### Pre-Flight Check

1. Read `AGENTS.md` and the approved spec in `spec/`.
   - **If no approved spec exists:** Stop immediately and tell the user to run `write-feature-spec` first.
2. Inspect the exact existing files, schemas, routes, components, and tests in the codebase that this feature will touch. Verify every assumption against real code.

### Phase 2: Plan (`tasks/plan.md`)

Save the technical design to `tasks/plan.md` (create `tasks/` if it does not exist). Cover:

1. **Major Components & Dependency Graph**
   - Identify each component/layer (schema, domain/service logic, API/routes, UI states, background jobs) and draw the dependency direction.
   - Determine exact build order (what must exist first).
2. **Vertical Slicing (Small Reviewable Increments)**
   - Slice end-to-end where possible (e.g., schema -> login service + unit tests -> login API + integration tests -> login UI + E2E tests) instead of building all UI screens blindly before the API exists.
3. **Parallel vs. Sequential Work**
   - Mark which slices must run sequentially and which can be built independently.
4. **Contracts, Files & UI States**
   - List exact files to create/modify and each file's single responsibility.
   - Define DB schema/migration changes, API request/response payloads, status codes (`200`, `400`, `401`, `429`, `500`), and UI states (idle, loading/submitting, validation error, server error, success).
5. **Risks & Mitigation Strategies**
   - Call out technical traps (race conditions, auth token leaks, backward compatibility, rate-limit storage) and how the design avoids them.
6. **Test Traceability Matrix & Verification Checkpoints**
   - Map **every** Acceptance Criterion (`AC-*`) and Edge Case (`EC-*`) from the spec to specific unit, integration, or E2E test files and test scenarios.

**Plan template (`tasks/plan.md`):**

```markdown
# Technical Plan: [Feature / Module Name]

Spec: spec/[SPEC-file].md
Status: draft

## 1. Components & Dependency Order
[Component list, dependency arrows, build order, parallel vs sequential]

## 2. Files to Create / Modify
| File | Action | Responsibility |
|---|---|---|
| [path] | Create / Modify | [Single responsibility] |

## 3. Data Model & Contracts
[Schema changes, API request/response shapes, error formats, UI states]

## 4. Risks & Mitigations
- **Risk:** [What could go wrong] -> **Mitigation:** [Concrete safeguard]

## 5. Test Strategy & Traceability Matrix
| Spec ID | Test Level | Test File | Scenario Covered |
|---|---|---|---|
| AC-1 | Integration | [path] | [Happy path] |
| EC-1 | Unit | [path] | [Edge case] |

## 6. Verification Checkpoints
- Checkpoint 1 (after core domain tasks): [test command]
- Checkpoint 2 (after API/UI integration): [full test + lint + build commands]
```

### Phase 3: Tasks (`tasks/todo.md`)

Break `tasks/plan.md` into discrete, sequential tasks saved to `tasks/todo.md` (unless `AGENTS.md` designates another tracker):

- **Single focused session:** Each task must be small enough to implement and verify in one focused pass.
- **File cap (`<= ~5 files`):** No task should require changing more than ~5 files. If it does, split it.
- **Dependency order:** Order tasks strictly by technical dependency, not perceived importance.
- **Tests paired with code:** Include the tests for a slice *inside* that task (or immediately adjacent), never as one giant "write all tests at the end" task.
- **Explicit acceptance & verification:** Every task specifies what must be true and the exact command/check to prove it.

**Task template (`tasks/todo.md`):**

```markdown
# Tasks: [Feature / Module Name]

Plan: tasks/plan.md
Spec: spec/[SPEC-file].md

- [ ] Task T-1: [Description]
  - Acceptance: [What must be true when done — referencing REQ-*, AC-*, EC-*]
  - Verify: [Exact test command, build, or check]
  - Files: [Up to ~5 files touched]
```

**Stop after writing `tasks/plan.md` and `tasks/todo.md` (CRITICAL).**

1. Summarize the architecture, risks, and task count.
2. Ask the human to approve the plan and tasks (or request changes).
3. **STOP YOUR TURN IMMEDIATELY.** Do NOT invoke `implement-from-spec` or write source code in this turn. Implementation starts only after approval in a later turn.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The spec is clear enough, I can skip plan.md and start coding" | Specs define *what*; plans define *how*. Without a plan, you invent file layouts, API formats, and DB changes on the fly. |
| "I'll write one task for 'Implement backend' and one for 'Add tests'" | Coarse tasks hide complexity, touch 15 files at once, and leave edge cases untested. Keep each task <=5 files with its own tests. |
| "Let me quickly build Task 1 right after writing todo.md" | Bypassing the human review gate removes the whole safety net of planning. Stop and get approval first. |
| "I don't need to map edge cases to tests in the plan" | Unmapped edge cases almost always get forgotten during coding. Trace every `EC-*` before writing code. |

## Red Flags

- Starting `plan-and-break-tasks` when no approved spec exists in `spec/`
- Writing `tasks/plan.md` without actually inspecting the existing codebase files
- Tasks touching more than ~5 files or missing a `Verify:` command
- Putting all tests in one final task instead of pairing tests with each vertical slice
- Writing application source code in the same turn as `tasks/plan.md` / `tasks/todo.md`

## Verification

Before proceeding to `implement-from-spec`, confirm:

- [ ] `tasks/plan.md` exists and traces directly to an approved spec in `spec/`
- [ ] Components, build order, parallel vs. sequential steps, and risks/mitigations are documented
- [ ] Every `AC-*` and `EC-*` in the spec is mapped to concrete tests in `tasks/plan.md`
- [ ] `tasks/todo.md` breaks the plan into dependency-ordered tasks, each touching <= ~5 files with `Acceptance`, `Verify`, and `Files`
- [ ] The human has reviewed and approved `tasks/plan.md` and `tasks/todo.md` in a later turn before coding starts
