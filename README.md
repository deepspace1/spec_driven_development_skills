# Spec-Driven Coding Skills

A portable, reusable 5-skill system for **Spec-Driven Development (SDD)**—built so AI agents never jump straight into "vibe coding" without project guardrails, clear specs, edge cases, task plans, and verified tests.

---

## The Gated Workflow

```text
  [0] create-agents-md      (Once per project: creates root AGENTS.md)
            │
            ▼
  [1] write-feature-spec    (Phase 0 Capability Map + Phase 1 Spec -> STOP FOR APPROVAL)
            │
            ▼
  [2] plan-and-break-tasks  (Phase 2 tasks/plan.md + Phase 3 tasks/todo.md -> STOP FOR APPROVAL)
            │
            ▼
  [3] implement-from-spec   (Phase 4: One task at a time + happy-path & edge-case tests)
            │
            ▼
  [4] verify-spec-done      (Phase 5: Fresh test/lint/build gates + AC/EC audit + delta fold-back)
```

---

## The 5 Skills (Plain-English Names)

| Skill | What It Means & Does | Key Output / Gate |
| :--- | :--- | :--- |
| **`create-agents-md`** | Builds the project's main `AGENTS.md` (Objective, Commands, Structure, Style snippet, Testing Strategy, and **Always / Ask first / Never** boundaries). | Root `AGENTS.md` + human review |
| **`write-feature-spec`** | Handles Scope Check (Capability Map for multi-module initiatives), surfaces assumptions, reframes vague goals into testable criteria, documents edge cases (`EC-*`), scopes V1 vs. Deferred V2, and writes Delta Specs for follow-up changes. | `spec/SPEC.md` (or `spec/SPEC-*.md`) + **HARD STOP** for human approval |
| **`plan-and-break-tasks`** | Translates an approved spec into component dependencies, vertical slices, contracts, test traceability matrix (`AC-*` & `EC-*`), and `<= 5`-file tasks. | `tasks/plan.md` & `tasks/todo.md` + **HARD STOP** for human approval |
| **`implement-from-spec`** | Executes `tasks/todo.md` one task at a time, loading only relevant spec sections/files, writing real tests for happy paths and every `EC-*`, and pausing/updating specs if design diverges. | Verified code + tests per task |
| **`verify-spec-done`** | Runs full tests, typecheck, lint, and build **fresh**, maps every `AC-*` and `EC-*` to executed test evidence, and folds shipped delta specs back into `SPEC.md`. | Spec Verification Report + `Status: verified` |

---

## Example: Building a "Login" Feature

1. **Once per project:**
   > *"Use `create-agents-md` to set up AGENTS.md for this repository."*
2. **Specify first (stops before planning or coding):**
   > *"Use `write-feature-spec` for user login."*
   - Agent surfaces assumptions (`ASSUMPTIONS I'M MAKING`), clarifies ambiguities, writes `spec/SPEC.md` with requirements, edge cases (`EC-1`..`EC-N`), boundaries, and deferred V2 ideas, then **stops**.
3. **Plan & break into tasks (after you approve the spec):**
   > *"Approved. Now run `plan-and-break-tasks`."*
   - Agent writes `tasks/plan.md` (files, DB/API contracts, UI states, `AC-*`/`EC-*` test matrix) and `tasks/todo.md` (`T-1`, `T-2`, ..., each `<= 5` files), then **stops**.
4. **Implement task-by-task (after you approve the plan):**
   > *"Approved. Run `implement-from-spec`."*
   - Agent builds and tests each task in dependency order without skipping edge cases.
5. **Verify completion:**
   > *"Run `verify-spec-done`."*
   - Agent runs all quality gates fresh and prints an evidence table proving every requirement and edge case passes.

---

## Install Across Any Project

```bash
chmod +x install.sh

# Install globally for Antigravity (~/.gemini/config/skills/)
./install.sh --antigravity

# Install globally for Claude Code (~/.claude/skills/)
./install.sh --claude

# Install globally for both
./install.sh --both

# Or install into one specific project (.agents/skills/)
./install.sh --project /path/to/your-project
```
# spec_drive_development_skills
