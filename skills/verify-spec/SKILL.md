---
name: verify-spec
description: >-
  Performs read-only cross-artifact consistency analysis across spec, plan, tasks, and git diff,
  then runs the full test suite, typecheck, linter, build, and secret or SAST checks fresh before
  marking work verified. Use after implement-spec completes tasks/todo.md, before opening a PR or
  declaring a feature done, or before archiving a delta spec with evolve-spec. Do NOT use as a
  substitute for writing specs (use specify-feature) or writing tests during build (use
  implement-spec).
license: MIT
compatibility: Designed for Antigravity, Claude Code, Cursor, Codex, and Gemini CLI (AgentSkills.io standard)
metadata:
  author: "Harsh Kumar"
  version: "1.0.0"
  category: "spec-driven-development"
---

# Verify Spec

## Overview

Prove with freshly executed output and line-level evidence—never memory, optimism, or filtered runs—that the implementation matches its spec, technical plan, and project constitution. Combines Spec Kit's read-only cross-artifact `analyze` pass (`spec <-> plan <-> tasks <-> git diff`) with fresh full-suite quality and security gates before closing out or archiving a spec.

## When to Use

- Immediately after `implement-spec` marks every task `[x]` in `tasks/todo.md`
- Before committing, opening a PR, or reporting any feature or bugfix as verified
- Before folding and archiving a brownfield delta spec (`spec/changes/<slug>/spec.md`) via `evolve-spec`

**When NOT to use:** As a replacement for writing specs (`specify-feature`), writing tests during coding (`implement-spec`), or planning architecture (`design-and-tasks`).

## The Verification Workflow

```text
LOAD ARTIFACTS ──→ CROSS-ARTIFACT ANALYZE ──→ FRESH QUALITY & SECURITY GATES ──→ REPORT & CLOSE OUT
                         │                                │
                 (CRITICAL / HIGH                 (Non-zero exit, skip,
                   drift found?)                   or missing evidence?)
                         ▼                                ▼
                    BLOCK VERIFIED                   BLOCK VERIFIED
```

### Step 1: Load Contract & Workspace Diff (Read-Only)

1. Read `AGENTS.md` (exact full-suite commands and Boundaries) and `.specify/constitution.md` (if present).
2. Read the active spec (`spec/SPEC.md`, `spec/SPEC-<module>.md`, or `spec/changes/<slug>/spec.md`), `tasks/plan.md`, and `tasks/todo.md`.
3. Run `git status` and `git diff` (staged + unstaged + untracked files) to inspect the actual workspace changes.
4. Confirm every task in `tasks/todo.md` is `[x]`. Any remaining `- [ ]` task is an automatic `HIGH` blocker.

### Step 2: Read-Only Cross-Artifact Analysis (`analyze`)

Audit all four artifacts (`spec <-> plan <-> tasks <-> git diff`) across four dimensions and rate every finding `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW`:

1. **Coverage Gaps:** Any `REQ-*`, `AC-*`, or `EC-*` without both production code (`file#L..`) and a real passing test; or any `tasks/todo.md` slice absent from the diff.
2. **Contradictions & Drift:** Code paths, status codes, schemas, or files in `git diff` that disagree with `tasks/plan.md` or the active spec, or unapproved scope not listed in the spec (`Out of Scope` violation).
3. **Constitution & Boundary Violations:** Violations of `.specify/constitution.md` invariants or `AGENTS.md` `Never` / `Ask first` rules (e.g., unapproved DB/dependency/auth changes, leaked stack traces, user enumeration).
4. **Underspecification & Weak Tests:** Tests that mock the unit under test, assert tautologies, skip cases, or ignore `EC-*` defensive branches.

**Hard Gate:** Any `CRITICAL` or `HIGH` finding **blocks `VERIFIED`**.

### Step 3: Execute Fresh Quality & Security Gates

Run every applicable check **fresh after the final edit**—never cite earlier runs or filtered test subsets as full passes:

1. **Full Automated Test Suite** (exact command from `AGENTS.md`)
2. **Typechecker** (if configured)
3. **Linter & Formatter Check** (if configured)
4. **Production Build** (if configured)
5. **Secret & SAST Hygiene Scan:** Run the repo's security/secret scanner if configured, and inspect `git diff` for hardcoded secrets/API keys, unsanitized SQL/command/XSS sinks, unsafe `eval`, raw error stack traces in responses, and leftover debug statements.

Record **verbatim** for every gate: `exact command` + `exit code` + `printed pass/fail/skip counts`. Any skipped test, relaxed assertion, or non-zero exit code blocks `VERIFIED`.

### Step 4: Output the Verification Report

Use [verification-report-template.md](./references/verification-report-template.md). Every claim must cite directly observed evidence (`file#L..` and verbatim `command + exit code + counts`). Output one of two verdicts:

- **`VERIFIED`:** Zero `CRITICAL`/`HIGH` cross-artifact findings, all quality and security gates exited `0` fresh with zero skipped tests, and 100% of `REQ-*`, `AC-*`, and `EC-*` entries have verified code + executed test evidence.
- **`GAPS FOUND`:** List exact blockers by severity (`CRITICAL`/`HIGH`/`MEDIUM`/`LOW`). Do **not** mark the feature complete—fix code/tests via `implement-spec` (or update drifted contracts via `design-and-tasks` / `specify-feature`), then re-run `verify-spec` fresh from Step 1.

### Step 5: Close Out Spec Lifecycle & Delta Archive Handoff

Only after achieving `VERIFIED`:

- **Main / Module Spec (`spec/SPEC*.md`):** Update `Status: verified` (and update module status in `spec/capability-map.md` if present).
- **Brownfield Delta Spec (`spec/changes/<slug>/spec.md`):** Hand off to `evolve-spec` archive step—fold `## ADDED`, `## MODIFIED`, and `## REMOVED Requirements` into canonical `spec/SPEC*.md`, bump the canonical spec version (`V1` -> `V2`), mark the delta `Status: archived` (or `implemented`), and move `spec/changes/<slug>/` to `spec/changes/archive/YYYY-MM-DD-<slug>/`.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "Tests passed two edits ago, no need to run the full suite again" | Two small edits break imports, types, or adjacent tests. Only fresh runs after the last edit count. |
| "I ran the new feature's test file; the rest is unchanged" | Regressions happen across shared helpers and schemas. Filtered runs never prove a full pass. |
| "Only one `MEDIUM` or `HIGH` drift exists, it's close enough" | Any `CRITICAL` or `HIGH` drift means the code and spec disagree. Resolve or update the spec before declaring `VERIFIED`. |
| "The delta spec passed, I'll fold it into SPEC.md later" | Unarchived deltas make `SPEC.md` lie about production behavior. Hand off to `evolve-spec` archive immediately. |

## Red Flags

- Declaring `VERIFIED` without verbatim `command + exit code + counts` from a fresh post-edit run
- Citing `file#L..` or test names from memory instead of directly inspecting the files and test output
- Counting skipped (`skip`/`xit`), mocked-out, or happy-path-only tests as proof of `EC-*` coverage
- Ignoring `CRITICAL`/`HIGH` cross-artifact drift or unapproved files in `git status` / `git diff`
- Closing a delta spec without folding changes into canonical `spec/` via `evolve-spec`

## Verification

Before reporting `VERIFIED` to the user, confirm:

- [ ] All tasks in `tasks/todo.md` are `[x]` and match `git diff` scope
- [ ] Cross-artifact `analyze` (`spec <-> plan <-> tasks <-> git diff`) found zero `CRITICAL` or `HIGH` issues
- [ ] Full test suite, typecheck, lint, build, and secret/SAST checks ran fresh after the final edit and exited `0` with zero skipped tests
- [ ] Every `REQ-*`, `AC-*`, and `EC-*` has verified `file#L..` code and executed test evidence in the Verification Report
- [ ] Spec lifecycle is closed out (`Status: verified` on main/module spec, or handed off to `evolve-spec` archive for delta specs)
