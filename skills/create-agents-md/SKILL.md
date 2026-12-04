---
name: create-agents-md
description: >-
  Creates or updates a lean root AGENTS.md project memory file and optional
  .specify/constitution.md architectural invariants before feature work begins.
  Use when starting a new repository, onboarding an existing codebase for
  AI-assisted coding, setting up Spec-Driven Development rules, or when
  build/test commands, module boundaries, or codebase landmines are missing or
  stale. Do NOT use for specifying a single feature (use specify-feature) or
  writing generic coding advice.
license: MIT
compatibility: >-
  Designed for Antigravity, Claude Code, Cursor, Codex, and Gemini CLI
  (AgentSkills.io standard)
metadata:
  author: "Harsh Kumar"
  version: "1.0.0"
  category: "spec-driven-development"
---

# Create Project AGENTS.md

## Overview

Write a concise, high-signal `AGENTS.md` at the repository root before building features. `AGENTS.md` is the permanent project memory shared across every AI session — it records exact verified commands, non-obvious module boundaries, known codebase landmines, and the Spec-Driven Development gate. Bloated instruction files cause context rot (higher token overhead and lower pass rates), so keep `AGENTS.md` under 150 lines and never duplicate rules a linter already enforces.

When a project has strict security, tenant-isolation, or architectural non-negotiables, pair `AGENTS.md` with `.specify/constitution.md` containing falsifiable invariants (`INV-*`).

## When to Use

- Starting a brand-new repository from scratch
- Onboarding an existing repository that lacks a root `AGENTS.md`
- Changing build, test, lint, migration, or dev tooling commands
- Seeing agents repeatedly break project conventions, import boundaries, or skip specs
- Establishing falsifiable architectural/security invariants in `.specify/constitution.md`

**When NOT to use:** Specifying a feature (use `specify-feature`), evolving a shipped feature (use `evolve-spec`), documenting generic coding best practices agents already know, or writing deep architecture essays (put those in `docs/ARCHITECTURE.md`).

## The Gated Workflow

```text
INSPECT REPO ──→ SURFACE ASSUMPTIONS ──→ DRAFT AGENTS.md (+ CONSTITUTION) ──→ HARD STOP: HUMAN REVIEW
```

Do not guess commands, directories, or architecture silently. Inspect first, surface assumptions, draft lean artifacts, and stop for human review.

### Step 1: Inspect the Repository (Read-Only)

1. Check for existing `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, and `.specify/constitution.md`.
2. Read build/package manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, `docker-compose.yml`, workspace configs).
3. Inspect top-level folders (`src/`, `app/`, `tests/`, `e2e/`, `spec/`, `tasks/`).
4. Inspect linter/formatter configs (`.eslintrc*`, `biome.json`, `ruff.toml`, `.prettierrc*`). **Rule:** anything enforced deterministically by a linter/formatter stays out of `AGENTS.md`.
5. Check monorepo layout: default to **one root `AGENTS.md`**. Only add nested `<package>/AGENTS.md` if a sub-package uses a distinct language, runtime, or test runner.

### Step 2: Surface Assumptions Immediately

Before writing any file, output what you detected or are assuming so the human can correct mistakes upfront:

```text
ASSUMPTIONS I'M MAKING:
1. Stack: <detected or proposed languages/frameworks/DB/test runner>
2. Commands: Install `<cmd>`, Dev `<cmd>`, Build `<cmd>`, Test `<cmd>`, Single Test `<cmd>`, Lint `<cmd>`, Types `<cmd>`
3. Spec & Task locations: `spec/` (`SPEC*.md`, `capability-map.md`, `changes/`) and `tasks/` (`plan.md`, `todo.md`)
4. SDD workflow: `create-agents-md` -> `specify-feature` -> `design-and-tasks` -> `implement-spec` -> `verify-spec` (plus `evolve-spec` for brownfield changes; trivial 1-2 file fixes fast-path)
5. Constitution: <not needed | create `.specify/constitution.md` for INV-*>
-> Correct me now or I'll proceed with these.
```

If the repository is empty, ask 3–5 concise questions covering project objective, tech stack, package manager, and non-negotiable boundaries before drafting.

### Step 3: Write Lean `AGENTS.md` and Optional Constitution

Use [agents-md-template.md](./references/agents-md-template.md) and keep `AGENTS.md` **under 150 lines**. Focus strictly on non-obvious, high-leverage facts:

1. **Objective & SDD Gate** — 1–2 sentences on what the repo does + mandatory 6-skill workflow (`create-agents-md`, `specify-feature`, `design-and-tasks`, `implement-spec`, `verify-spec`, `evolve-spec`) and the trivial `<= 1–2` file fast-path rule.
2. **Tech Stack** — Concrete versions of language, framework, DB, and test runner.
3. **Commands** — Exact executable commands with flags, especially **Single Test**, **Lint**, and **Typecheck**. Mark unverified commands on empty repos as `(planned — verify after init)`.
4. **Project Structure** — Top-level folders and non-obvious module/import boundaries.
5. **Non-Obvious Conventions & Landmines** — 1 short real code snippet for patterns linters miss (e.g., typed error return, auth wrapper) + concrete repo footguns (e.g., UTC timestamps, generated code paths, test DB reset behavior).
6. **Testing Strategy** — Runner, unit vs. integration vs. E2E split, and mandatory `EC-*` edge-case coverage.
7. **Three-Tier Boundaries** — Concrete `Always`, `Ask first`, and `Never` rules.

**Optional `.specify/constitution.md`:** If the project has strict security, multi-tenant, data-integrity, or architectural invariants, create `.specify/constitution.md` using [constitution-template.md](./references/constitution-template.md). Every invariant (`INV-*`) MUST be **falsifiable** (verifiable as pass/fail by `verify-spec`), never aspirational prose.

**Single Source of Truth:** Keep `AGENTS.md` as the sole instruction file at the root. Do NOT copy its body into `CLAUDE.md` or `GEMINI.md` (duplicates drift). If a tool ignores `AGENTS.md`, add only a one-line pointer (`See AGENTS.md`).

### Step 4: HARD STOP for Human Review

After saving `AGENTS.md` (and `.specify/constitution.md` if requested):

1. Summarize what was written and list any unverified or planned commands.
2. Ask the human to review, adjust landmines/boundaries, and confirm.
3. **STOP YOUR TURN.** Do not start feature specs or implementation in the same turn.

## Keeping `AGENTS.md` Alive

- **Update when tooling changes** — New test flags, migration commands, or directories go into `AGENTS.md` immediately.
- **Capture real agent mistakes** — Whenever an agent hits a repo-specific trap, add one crisp bullet under Landmines so it never repeats.
- **Prune ruthlessly** — Delete obsolete notes and linter-covered rules to stay under 150 lines.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The repo is small, we don't need AGENTS.md" | Without `AGENTS.md`, every new session guesses test commands, folder layout, and whether SDD applies. |
| "I'll list every style and formatting rule in AGENTS.md" | Bloated instruction files cause context rot. Let linters enforce formatting; keep `AGENTS.md` under 150 lines of non-obvious facts. |
| "I'll copy AGENTS.md into CLAUDE.md and GEMINI.md too" | Duplicate rule files drift within days. Keep one `AGENTS.md` and use one-line pointers only if needed. |
| "I'll guess `npm test` without checking package.json" | Guessing wrong commands wastes turns failing. Always verify scripts in manifests or mark as planned. |
| "I'll write 'code must be clean and secure' in constitution.md" | Unfalsifiable platitudes cannot be audited. Every `INV-*` needs a concrete pass/fail verification check. |

## Red Flags

- `AGENTS.md` exceeding 150 lines with generic coding advice or prose architecture essays
- Duplicating ESLint/Prettier/Ruff formatting rules inside `AGENTS.md`
- Listing commands not verified against repo manifests (without marking them planned)
- Omitting the single-test command, Three-Tier Boundaries, or the 6-skill SDD gate
- Writing unfalsifiable fluff in `.specify/constitution.md`
- Moving straight into feature specs or coding without human review of `AGENTS.md`

## Verification

Before closing `create-agents-md`, confirm:

- [ ] `AGENTS.md` exists at repo root and is under 150 lines
- [ ] Every command in `AGENTS.md` was verified in manifests (or explicitly marked planned for an empty repo)
- [ ] No linter-enforceable formatting rules or generic advice bloat `AGENTS.md`
- [ ] Mandatory workflow references `create-agents-md`, `specify-feature`, `design-and-tasks`, `implement-spec`, `verify-spec`, and `evolve-spec`
- [ ] Three-tier Boundaries (`Always`, `Ask first`, `Never`) and known landmines are concrete
- [ ] If created, `.specify/constitution.md` contains only falsifiable `INV-*` rules with audit checks
- [ ] Human has reviewed and confirmed `AGENTS.md`
