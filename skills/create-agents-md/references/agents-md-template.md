# AGENTS.md Canonical Reference Template

Keep root `AGENTS.md` under **150 lines**. Include only non-obvious commands, boundaries, landmines, and patterns a linter cannot enforce.

```markdown
# [Project Name] — AGENTS.md

## Objective & Workflow
[1–2 sentences: what this project does and who uses it.]

**Mandatory Spec-Driven Development (SDD) Workflow:**
Do not write implementation code for features or multi-file changes without an approved spec and plan:
1. `create-agents-md` -> Maintain this root `AGENTS.md` (and optional `.specify/constitution.md`).
2. `specify-feature` -> Save `spec/SPEC.md` (or `spec/capability-map.md` + `spec/SPEC-<module>.md`) and **stop for approval**.
3. `design-and-tasks` -> Save `tasks/plan.md` and `tasks/todo.md` and **stop for approval**.
4. `implement-spec` -> Execute one task at a time via TDD (`Red -> Green -> Refactor`), loading only active slice context.
5. `verify-spec` -> Run cross-artifact audit + fresh test/lint/type/security gates with verbatim proof.
6. `evolve-spec` -> For changes to shipped specs, write `spec/changes/<slug>/proposal.md` + delta `spec.md`, run steps 3–5, then archive back into `spec/SPEC*.md`.

*Fast-Path Exception:* Skip full SDD ceremony for trivial `<= 1–2` file bugfixes or typo fixes with unambiguous requirements; still run relevant tests before finishing.

## Tech Stack
- [Language / Framework / Runtime / Database / Test Runner with exact versions]

## Commands
```text
Install: [e.g., pnpm install]
Dev:     [e.g., pnpm dev]
Build:   [e.g., pnpm build]
Test:    [e.g., pnpm test]
Single:  [e.g., pnpm vitest run path/to/file.test.ts]
Lint:    [e.g., pnpm lint]
Types:   [e.g., pnpm typecheck]
```

## Project Structure & Module Boundaries
```text
src/           -> Application source code ([note non-obvious import rules])
tests/         -> Unit and integration tests
spec/          -> Canonical specs (`SPEC*.md`), `capability-map.md`, `changes/`
tasks/         -> Active `plan.md` and `todo.md`
.specify/      -> Optional `constitution.md` architectural/security invariants
```
*(Monorepo note: Keep one root `AGENTS.md`. Add nested `<pkg>/AGENTS.md` only for packages with a different runtime or test runner.)*

## Non-Obvious Conventions & Landmines
[1 short real code snippet showing a project-specific pattern linters do not catch (e.g., typed Result return, auth guard).]
```ts
// Example: validated input + explicit typed error return
```
- **Landmine:** [e.g., All DB timestamps are UTC; never use local `Date` formatting in queries.]
- **Landmine:** [e.g., `src/generated/` is overwritten by `pnpm codegen` — never edit manually.]

## Testing Strategy
- Runner: [e.g., Vitest / Pytest / Playwright]
- Levels: Unit tests for pure domain logic; integration tests for API/DB boundaries (real DB, no mocking unit under test); E2E for critical flows.
- Coverage: Every `AC-*` and `EC-*` in the active `spec/` must map to an executed test.

## Boundaries
- **Always:** Read `AGENTS.md` (and `.specify/constitution.md` if present) + active `spec/` before editing; run tests, lint, and typecheck before finishing; update specs via `evolve-spec` if contracts change.
- **Ask first:** Database schema migrations, adding dependencies, changing CI/CD, auth/security middleware, or public API contracts.
- **Never:** Commit secrets or `.env` files, edit vendor/generated directories (`node_modules/`, `dist/`), or delete/weaken failing tests without approval.
```
