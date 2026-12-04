# Spec Verification Report Template

Use this template in Step 4 of `verify-spec`. Never fill fields from memory—every file path, line range, command, exit code, and count must come from direct tool output after the final edit.

```markdown
## Spec Verification Report: [Feature / Change Name]

- **Spec:** `spec/[SPEC-file].md` (or `spec/changes/[change-slug]/spec.md`)
- **Plan:** `tasks/plan.md`
- **Tasks:** `tasks/todo.md` ([X]/[X] tasks checked `[x]`)
- **Branch / Commit:** `[branch]` (`[short-sha]` + dirty/clean status)
- **Verdict:** **VERIFIED** | **GAPS FOUND**

---

### 1. Cross-Artifact Analysis (`spec <-> plan <-> tasks <-> git diff`)

Audit findings rated `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW` (any `CRITICAL` or `HIGH` blocks `VERIFIED`):

| Severity | Category | Artifact / Location | Finding | Status |
|---|---|---|---|---|
| `NONE` / `HIGH` | Coverage Gap / Contradiction / Constitution / Underspecification | `path/to/file#L10-L25` | [Exact mismatch or `No drift detected`] | PASS / BLOCKER |

### 2. Fresh Quality & Security Gates

Executed **fresh after the final edit**:

| Gate | Exact Command | Exit Code | Printed Counts / Result | Status |
|---|---|---|---|---|
| **Full Test Suite** | `[exact command from AGENTS.md]` | `0` | `[e.g., 48 passed, 0 failed, 0 skipped]` | PASS / FAIL |
| **Typecheck** | `[exact command or N/A]` | `0` | `[exact summary]` | PASS / FAIL / N/A |
| **Lint / Format** | `[exact command or N/A]` | `0` | `[0 errors, 0 warnings]` | PASS / FAIL / N/A |
| **Production Build** | `[exact command or N/A]` | `0` | `[exact build output]` | PASS / FAIL / N/A |
| **Secret / SAST Scan** | `[scanner command + diff grep]` | `0` | `[0 secrets, 0 unsafe sinks in git diff]` | PASS / FAIL |

### 3. Spec Coverage & Traceability Matrix (`REQ-*` / `AC-*` / `EC-*`)

Every item from the active spec must have verified code and executed test evidence:

| Spec ID | Requirement / Edge Case | Production Code | Executed Test Evidence | Status |
|---|---|---|---|---|
| `REQ-1` / `AC-1` | [Summary] | `src/path/file.ts#L15-L48` | `tests/integration/file.test.ts#L20-L44` (`test name`) | PASS / GAP |
| `EC-1` | [Edge case summary] | `src/path/file.ts#L22-L30` | `tests/unit/file.test.ts#L50-L68` (`test name`) | PASS / GAP |

### 4. Scope & Hygiene Check

- **`git status` / `git diff` scope:** [All changed/untracked files match `tasks/todo.md` — or list unexpected files]
- **`Out of Scope (Deferred)` check:** [Confirmed zero deferred items slipped into production code]
- **Security & Error Hygiene:** [Generic 401/500 messages, no leaked stack traces, no debug logs/secrets]

### 5. Close-Out & Next Action

- **If `GAPS FOUND`:** [List exact blockers to fix via `implement-spec` / `design-and-tasks`, then re-run `verify-spec`.]
- **If `VERIFIED` (Main/Module Spec):** Updated `Status: verified` in `spec/[SPEC-file].md`.
- **If `VERIFIED` (Delta Spec):** Ready for `evolve-spec` archive step -> fold into canonical `spec/SPEC*.md`, bump version (`V[N]` -> `V[N+1]`), and move `spec/changes/[change-slug]/` to `spec/changes/archive/YYYY-MM-DD-[change-slug]/`.
```
