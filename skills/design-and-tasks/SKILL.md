---
name: design-and-tasks
description: >-
  Translates an approved specification into a technical implementation plan (tasks/plan.md) and a
  dependency-ordered, context-sliced task breakdown (tasks/todo.md) with 5 files or fewer per
  task. Use after the human approves a spec from specify-feature or a delta spec from evolve-spec
  (Phase 2 and Phase 3 of Spec-Driven Development), or whenever a specification needs architecture
  contracts, vertical slicing, test traceability, and atomic tasks before coding begins. Do NOT use
  for writing requirements from scratch (use specify-feature), editing brownfield deltas (use
  evolve-spec), or writing application source code (use implement-spec).
license: MIT
compatibility: Designed for Antigravity, Claude Code, Cursor, Codex, and Gemini CLI (AgentSkills.io standard)
metadata:
  author: "Harsh Kumar"
  version: "1.0.0"
  category: "spec-driven-development"
---

# Design and Tasks

## Overview

Translate an approved specification (`spec/SPEC*.md` or `spec/changes/<slug>/spec.md`) into a concrete technical blueprint (`tasks/plan.md`) and a dependency-ordered checklist of self-contained, testable vertical slices (`tasks/todo.md`). A strong plan exposes data flow, exact file boundaries, contracts, risks, and test traceability before a single source file is modified.

## When to Use

- Immediately after the human approves a spec from `specify-feature` (`spec/SPEC.md` or `spec/SPEC-<module>.md`)
- After the human approves a brownfield delta spec from `evolve-spec` (`spec/changes/<change-slug>/spec.md`)
- When existing code constraints require revising the technical design and task slices before coding

**When NOT to use:** Before a spec is written and approved (use `specify-feature` or `evolve-spec` first), for trivial 1–2 file bugfixes covered by the fast-path note, or to write application source code (use `implement-spec`).

## The Gated Workflow

```text
PRECONDITION GATE ──→ PHASE 2: PLAN (tasks/plan.md) ──→ PHASE 3: TASKS (tasks/todo.md) ──→ HARD STOP
       │                                                                                         │
  (Blocks if spec                                                                         Human reviews
   has [NEEDS CLARIFICATION]                                                              & approves
   or isn't approved)                                                                     before coding
```

**Do NOT write application source code during this skill.** Your deliverables are `tasks/plan.md` and `tasks/todo.md` (or the tracker designated in `AGENTS.md`), followed by a Hard Stop for human approval.

### Step 1: Precondition Gate (Blocks If Spec Unready)

Before designing anything, read `AGENTS.md`, `.specify/constitution.md` (if present), and the active spec (`spec/SPEC.md`, `spec/SPEC-<module>.md`, or `spec/changes/<change-slug>/spec.md` + `proposal.md`).

**STOP and refuse to plan if any of these fail:**

1. **Missing spec:** No active spec exists -> direct the user to `specify-feature` (or `evolve-spec` for brownfield changes).
2. **Unresolved ambiguity:** The spec still contains `[NEEDS CLARIFICATION]` markers or unresolved `Open Questions` -> return to `specify-feature` clarify mode first.
3. **Unapproved spec:** The spec `Status:` is not `approved` (e.g., still `draft` or `proposed`) -> ask the user to review and approve the spec first.
4. **Blocked module dependency:** If `spec/capability-map.md` exists and the active module depends on an unverified upstream module, finish/verify the upstream module first (unless explicitly mocked/stubbed at the boundary with user consent).

Next, inspect the real codebase files, schemas, routes, components, configs, and test suites that this feature touches. Verify every file path, symbol, and constraint against actual code—never guess from memory.

### Step 2: Phase 2 — Technical Plan (`tasks/plan.md`)

Use [plan-template.md](./references/plan-template.md) and write the design to `tasks/plan.md` (create `tasks/` if needed). Cover six non-negotiable elements:

1. **Components & Dependency Graph:** Map layers (schema/migration, domain/service, API/routes, UI states, background jobs) with one-way dependency arrows (DAG, no cycles) and exact build order.
2. **Vertical Slicing & Parallelism:** Slice end-to-end where possible (e.g., migration + domain service + unit tests -> API route + integration tests -> UI flow + E2E tests) instead of horizontal "all UI before API" batches. Mark independent slices `[P]` and dependent ones sequential.
3. **Exact File Inventory & Contracts:**
   - Every file to create or modify and its single responsibility.
   - DB schema/migration deltas (flagging `Ask first` rules from `AGENTS.md`).
   - API request/response payloads, validation rules, error shapes, and exact HTTP status codes (`200`, `400`, `401`, `403`, `409`, `429`, `500`).
   - UI states (`idle`, `loading/submitting`, `validation error`, `server error`, `empty`, `success`) and double-submit guards.
4. **Constitution & 5-Pillar Safeguards:** Confirm alignment with `.specify/constitution.md` invariants and explicitly design for validation boundaries, authN/authZ/RLS before logic, TOCTOU/locking, idempotency/retries/rollbacks, and structured observability.
5. **Risks & Mitigations:** Document concrete failure modes (race conditions, secret leaks, backward compatibility, rate-limit storage) and how the design prevents them.
6. **Test Traceability Matrix & Checkpoints:** Map **every** `REQ-*`, `AC-*`, and `EC-*` from the active spec to its test level (unit/integration/E2E), exact test file, and scenario, plus Verification Checkpoints between build phases.

### Step 3: Phase 3 — Context-Sliced Tasks (`tasks/todo.md`)

Use [tasks-template.md](./references/tasks-template.md) and write the task breakdown to `tasks/todo.md` (unless `AGENTS.md` specifies another tracker). Combine Spec Kit checklist notation with BMAD self-contained context sharding:

- **Task line format:** `- [ ] T001 [P] [US1] Description (path/to/primary-file)`
  - Include `[P]` *only* when the task touches disjoint files and has zero dependency on unfinished sibling tasks.
  - Include `[US#]` (or `[M-#]` / `[REQ-*]`) to tie the slice to its user story or capability.
- **5 files or fewer per task (Hard Cap):** No task may modify or create more than 5 files. If a task exceeds 5 files, split it into smaller vertical slices.
- **Self-contained context slice:** Every task block includes:
  - `Spec Slice:` exact `REQ-*`, `AC-*`, `EC-*` IDs and key behavioral constraints
  - `Plan Slice:` section/contract reference in `tasks/plan.md`
  - `Acceptance:` falsifiable completion criteria
  - `Verify:` exact runnable test/lint/build command for this slice
  - `Files:` explicit list of 5 files or fewer
- **Paired tests inside every slice:** Pair production code and its real happy-path + `EC-*` tests in the same task. Never create a giant "write all tests at the end" task.
- **Strict dependency order:** Order `T001`, `T002`, ... by technical dependency, placing Verification Checkpoint rows after major layer boundaries.

### Step 4: Hard Stop Gate (CRITICAL)

Once `tasks/plan.md` and `tasks/todo.md` are written:

1. Summarize the architecture, key risks/mitigations, `REQ-*`/`AC-*`/`EC-*` coverage count, and total task count (noting parallel `[P]` opportunities).
2. Ask the human to review and approve `tasks/plan.md` and `tasks/todo.md` (once approved, `tasks/plan.md` moves from `Status: draft` to `Status: approved`).
3. **STOP YOUR TURN IMMEDIATELY.** Do NOT invoke `implement-spec` or modify any application source file in this turn. Implementation begins only after human approval in a later turn.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The spec still has one `[NEEDS CLARIFICATION]`, I'll resolve it in the plan" | Spec ambiguity becomes architecture rework. Block and clarify in `specify-feature` before designing. |
| "The spec is clear enough; I can skip `plan.md` and code directly" | Specs define *what*; plans define *how*. Without `plan.md`, file layouts, status codes, and DB changes get invented ad hoc. |
| "I'll make one task for 'Implement backend' and one for 'Write tests'" | Coarse tasks exceed 5 files, cause context rot, and drop edge cases. Keep every task to 5 files or fewer with paired tests. |
| "I'll start implementing `T001` right after writing `todo.md` to save a turn" | Bypassing the Hard Stop removes human review of architecture and file boundaries before code churn begins. |
| "I only mapped `AC-*` happy paths; `EC-*` cases are obvious" | Unmapped `EC-*` cases are consistently forgotten during coding. Every `REQ-*`, `AC-*`, and `EC-*` belongs in the matrix. |

## Red Flags

- Planning when the active spec contains `[NEEDS CLARIFICATION]`, unresolved `Open Questions`, or `Status: draft`
- Writing `tasks/plan.md` without inspecting real codebase files and manifests first
- Tasks touching more than 5 files, missing a `Verify:` command, or lacking `Spec Slice:` / `Acceptance:`
- Putting all tests in one final task instead of pairing tests with every vertical slice
- Writing application source code or invoking `implement-spec` in the same turn as `tasks/plan.md` / `tasks/todo.md`

## Verification

Before proceeding to `implement-spec` (in a later turn after approval), confirm:

- [ ] Active spec has zero `[NEEDS CLARIFICATION]` markers and `Status: approved`
- [ ] `tasks/plan.md` follows [plan-template.md](./references/plan-template.md), cites real inspected files, and satisfies `.specify/constitution.md` (if present)
- [ ] Every `REQ-*`, `AC-*`, and `EC-*` in the active spec is mapped to concrete tests in `tasks/plan.md`
- [ ] `tasks/todo.md` uses `- [ ] T001 ...` format with 5 files or fewer per task, paired tests, `Spec Slice`, `Acceptance`, `Verify`, and `Files`
- [ ] The turn stopped after saving `tasks/plan.md` and `tasks/todo.md`; human approval arrived before any coding began
