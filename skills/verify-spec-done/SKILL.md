---
name: verify-spec-done
description: >-
  Audits an implemented feature against its spec, plan, and AGENTS.md before declaring work
  done. Runs full test suites, typechecks, linters, and builds fresh, traces every acceptance
  criterion and edge case (EC-*) to executed test evidence, and folds shipped delta specs back
  into the main spec. Use after implement-from-spec finishes or whenever verifying completion.
---

# Verify Spec Done

## Overview

Prove with freshly executed evidence—not memory or optimism—that the implementation satisfies every requirement, edge case (`EC-*`), and acceptance criterion (`AC-*`) in the spec, passes all quality gates, and keeps the repository specs accurate after shipping.

## When to Use

- Immediately after `implement-from-spec` checks off all tasks in `tasks/todo.md`
- Before committing, opening a PR, or reporting a feature as "complete"
- After fixing bugs found during review or finishing a delta spec (`spec/SPEC-<change>.md`)

**When NOT to use:** As a substitute for writing specs (`write-feature-spec`) or writing tests during implementation (`implement-from-spec`).

## The Verification Workflow

```text
LOAD CONTRACT ──→ RUN FRESH QUALITY GATES ──→ TRACE AC/EC EVIDENCE ──→ REPORT & CLOSE OUT
```

### Step 1: Load the Contract

Read:
1. `AGENTS.md` (exact full-suite test, typecheck, lint, build commands, and Boundaries)
2. Active spec in `spec/` (`spec/SPEC.md`, `spec/SPEC-<module>.md`, or `spec/SPEC-<change>.md`)
3. `tasks/plan.md` and `tasks/todo.md` (confirm every task is `[x]`)

### Step 2: Run All Quality Gates Fresh

Run these commands **fresh after the final edit** (never cite earlier runs, and never cite filtered runs as full passes):

1. Full automated test suite (exact command from `AGENTS.md`)
2. Typechecker (if applicable)
3. Linter / formatter check
4. Production build (if applicable)

Record the exact commands executed, exit codes, and printed pass/fail/skip counts. Any skipped test or relaxed assertion is a failure to investigate.

### Step 3: Trace Every Acceptance Criterion & Edge Case

Inspect the production files and test files directly—do not assume a test covers an edge case just because the filename sounds right:

- **Every `AC-*`:** Confirm the implementing code path and the exact executed passing test.
- **Every `EC-*`:** Confirm both real defensive handling in production code AND a passing automated test exercising that scenario.
- **Defect & Boundary Sweep:**
  - Generic/safe error messages (no leaked stack traces or user enumeration)
  - Proper validation and status codes matching `tasks/plan.md`
  - UI loading, double-submit guard, error, and empty states wired cleanly (if UI)
  - Zero hardcoded secrets, debug leftovers, or unapproved scope
  - Zero spec drift between code and `spec/`

### Step 4: Output the Spec Verification Report

Present concrete, observed evidence:

```markdown
## Spec Verification Report: [Feature / Module Name]

### Quality Gates (Fresh Runs)
- **Tests:** PASS / FAIL (`<command>` -> `<exact printed counts>`)
- **Typecheck:** PASS / FAIL / N/A (`<command>`)
- **Lint:** PASS / FAIL / N/A (`<command>`)
- **Build:** PASS / FAIL / N/A (`<command>`)

### Spec Coverage Matrix
| ID | Requirement / Edge Case | Implementation Location | Executed Test Evidence | Status |
|---|---|---|---|---|
| AC-1 | ... | `path/to/file#L..` | `path/to/test` (`test name`) | PASS / GAP |
| EC-1 | ... | `path/to/file#L..` | `path/to/test` (`test name`) | PASS / GAP |

### Verdict
- **VERIFIED** (all quality gates and spec items pass) OR **GAPS FOUND** (exact blockers listed)
```

### Step 5: Close Out Spec Lifecycle

- **If any `GAP` or `FAIL` exists:** Do **not** mark the feature done. Fix the gap (updating code/tests via `implement-from-spec`), then re-run `verify-spec-done` from Step 2.
- **If everything passes:**
  - For a main spec: update `Status: verified` in `spec/SPEC*.md`.
  - For a **delta spec** (`spec/SPEC-<change>.md`): fold the shipped changes back into the original `SPEC.md`, bump the original spec's version (`V1` -> `V2`), and set `Status: implemented` on the delta spec so the original spec always reflects the current system.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "Tests passed two edits ago, no need to re-run" | Two edits can silently break types, imports, or edge cases. Only fresh runs after the final edit count. |
| "I ran the one new test file; the rest is probably fine" | Regressions happen in existing modules. Run the full suite before declaring done. |
| "The happy path passes, so the feature works" | Most production bugs live in `EC-*` edge cases (empty inputs, rate limits, races, errors). Verify every single one. |
| "The delta spec passed, I'll update SPEC.md later" | Unfolded delta specs make `SPEC.md` lie about the current system. Fold it in and bump the version immediately. |

## Red Flags

- Reporting tests as passing without running them fresh after the final edit
- Counting skipped, mocked-out, or tautological tests as proof of an `AC-*` or `EC-*`
- Leaving unchecked tasks in `tasks/todo.md`
- Declaring "VERIFIED" while any linter, typecheck, or build warning/error remains unresolved
- Shipping a delta spec without folding its behavior into the original spec

## Verification

Before telling the user the feature is complete, confirm:

- [ ] All tasks in `tasks/todo.md` are checked `[x]`
- [ ] Full test suite, typecheck, lint, and build ran fresh after the last edit and exited 0 with no skipped tests
- [ ] Every `AC-*` and `EC-*` in `spec/` has verified code + executed passing test evidence in the Verification Report
- [ ] Spec `Status:` is updated (`verified` for main spec; delta folded back + version bumped + delta marked `implemented`)
- [ ] Only directly observed file paths, symbols, commands, and outputs are reported
