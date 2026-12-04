---
name: create-agents-md
description: >-
  Creates or updates the project's main AGENTS.md file before any feature work begins. Use when
  starting a brand-new repository, onboarding an existing codebase for AI-assisted coding, or
  when commands, project structure, code style, testing strategy, or agent boundaries are missing
  or outdated. Use when the user asks to create AGENTS.md, set up project AI rules, or establish
  the Spec-Driven Development workflow for a repository.
---

# Create Project AGENTS.md

## Overview

Write a concise, project-specific `AGENTS.md` at the repository root before building features. `AGENTS.md` is the permanent project constitution shared across every AI session — it tells the agent how this repository works, what commands actually run, what style to follow, and where the hard boundaries are. Code without project guardrails drifts across features.

## When to Use

- Starting a brand-new project from scratch
- Opening an existing repository that has no `AGENTS.md`
- Adding new tooling (test runner, linter, database migrations) that changes project commands
- Noticing the AI repeatedly violating project patterns, wrong folder paths, or skipping specs

**When NOT to use:** Inside a single feature task that only needs a feature spec (use `write-feature-spec` instead), or for generic programming advice agents already know.

## The Gated Workflow

```
INSPECT REPO ──→ SURFACE ASSUMPTIONS ──→ DRAFT AGENTS.md ──→ HUMAN REVIEW
```

Do not guess commands or architecture silently. Inspect first, surface assumptions, write a lean `AGENTS.md`, and pause for confirmation.

### Step 1: Inspect the Repository

Scan the repository before asking questions:

1. Check for existing `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, or `.agents/` files.
2. Read package/build manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, `docker-compose.yml`).
3. Inspect top-level folders (`src/`, `app/`, `tests/`, `e2e/`, `spec/`, `tasks/`).
4. Check linter/formatter configs (`.eslintrc*`, `biome.json`, `ruff.toml`, `prettier*`). Never duplicate rules in `AGENTS.md` that a linter already enforces deterministically.

### Step 2: Surface Assumptions Immediately

Before writing `AGENTS.md`, list what you inferred or are assuming so the human can correct anything wrong upfront:

```text
ASSUMPTIONS I'M MAKING:
1. Stack: <detected or proposed stack>
2. Commands: Build `<cmd>`, Test `<cmd>`, Lint `<cmd>`, Dev `<cmd>`
3. Spec & Task locations: `spec/` for specs (`SPEC.md`, `SPEC-*.md`) and `tasks/` for plans/todos (`tasks/plan.md`, `tasks/todo.md`)
4. Mandatory workflow: `write-feature-spec` -> `plan-and-break-tasks` -> `implement-from-spec` -> `verify-spec-done`
→ Correct me now or I'll proceed with these.
```

If the repository is empty, ask 3–5 concise questions covering objective, tech stack, package manager, and hard boundaries before proceeding.

### Step 3: Write `AGENTS.md` Covering Six Core Areas

Use [agents-md-template.md](./references/agents-md-template.md) and cover these six areas cleanly (keep the entire file under ~150 lines):

1. **Objective** — What this project is, who it serves, and the core workflow rule (`write-feature-spec` -> `plan-and-break-tasks` -> `implement-from-spec` -> `verify-spec-done`).
2. **Commands** — Full executable commands with flags, not just tool names (including single-test execution).
   ```text
   Build: npm run build
   Test: npm test -- --coverage
   Single Test: npm test -- path/to/file.test.ts
   Lint: npm run lint -- --fix
   Dev: npm run dev
   ```
3. **Project Structure** — Where source code, tests, specs (`spec/`), and task plans (`tasks/`) live.
4. **Code Style** — One real code snippet showing your project's style beats three paragraphs describing it. Focus on project-specific patterns linters cannot catch (e.g., error return shape, import boundaries).
5. **Testing Strategy** — Framework, test locations, coverage expectations, and test levels (unit vs. integration vs. E2E) plus mandatory edge-case coverage.
6. **Boundaries** — Three-tier system:
   - **Always do:** Read `AGENTS.md` and active `spec/`, run tests before finishing, keep specs updated when design changes
   - **Ask first:** Database schema changes, adding dependencies, changing CI/auth/public API contracts
   - **Never do:** Commit secrets, edit vendor/build folders, remove or weaken failing tests without approval

**Tool compatibility:** Keep `AGENTS.md` as the single source of truth at the repo root. Do not duplicate its full text into `GEMINI.md` or `CLAUDE.md` (which causes drift). Only add a one-line pointer if a specific tool does not read `AGENTS.md`.

**Stop after writing `AGENTS.md`.** Summarize what was written, list any unverified commands (e.g., on an empty repo), and ask the human to approve or adjust it before starting feature specs.

## Keeping AGENTS.md Alive

- **Update when tooling changes** — New test flags, linters, or directories go into `AGENTS.md` immediately.
- **Update from real agent mistakes** — Whenever an agent breaks a repo convention, add one crisp rule so it never repeats.
- **Commit `AGENTS.md`** — Version control it alongside the code.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The repo is small, we don't need AGENTS.md" | Without `AGENTS.md`, every new chat guesses test commands, folder paths, and whether to skip specs. |
| "I'll put every style rule in AGENTS.md" | Bloated `AGENTS.md` files waste context budget. Offload formatting to linters; keep `AGENTS.md` under ~150 lines. |
| "I'll copy AGENTS.md into CLAUDE.md and GEMINI.md too" | Duplicate rule files drift within a week. Keep one `AGENTS.md` as the single source of truth. |
| "I'll skip asking about missing commands and guess `npm test`" | Guessing wrong commands wastes turns failing. Verify from `package.json`/manifests or ask. |

## Red Flags

- Writing generic filler like *"write clean, maintainable code"* in `AGENTS.md`
- Including commands you didn't verify in repo manifests
- Letting `AGENTS.md` grow past ~150 lines with giant prose architecture essays (move deep docs to `docs/ARCHITECTURE.md`)
- Omitting the three-tier Boundaries (`Always` / `Ask first` / `Never`)
- Omitting the Spec-Driven Development gate so agents fall back to vibe coding

## Verification

Before approving `AGENTS.md` and moving to feature work, confirm:

- [ ] `AGENTS.md` exists at the repository root and is concise (~150 lines or less)
- [ ] All six core areas are covered (Objective, Commands, Project Structure, Code Style snippet, Testing Strategy, Boundaries)
- [ ] All listed commands match real project scripts/tooling (or are marked as planned for an empty repo)
- [ ] Mandatory workflow explicitly requires `write-feature-spec` -> `plan-and-break-tasks` -> `implement-from-spec` -> `verify-spec-done`
- [ ] Three-tier Boundaries (`Always`, `Ask first`, `Never`) are concrete and non-generic
- [ ] Human has reviewed and confirmed `AGENTS.md`
