# [Project Name] — AGENTS.md

> Single source of truth for AI coding agents working in this repository.
> (Generate or customize with the `create-agents-md` skill.)

## Objective
[1–2 sentences: what this project does and who uses it.]

**Mandatory Workflow (Spec-Driven Development):**
Do not write implementation code for new features or multi-file changes without an approved spec and plan:
1. `write-feature-spec` -> Save `spec/SPEC.md` (or `spec/capability-map.md` + `spec/SPEC-<module>.md`, or `spec/SPEC-<change>.md`) and **stop for human approval**.
2. `plan-and-break-tasks` -> Save `tasks/plan.md` and `tasks/todo.md` and **stop for human approval**.
3. `implement-from-spec` -> Execute one task at a time with real happy-path and edge-case tests.
4. `verify-spec-done` -> Run full quality gates fresh and prove every acceptance criterion and edge case passes.

## Tech Stack
- [Language / Framework / Runtime / Database / Test Runner with versions]

## Commands
```text
Install: [e.g., pnpm install]
Dev:     [e.g., pnpm dev]
Build:   [e.g., pnpm build]
Test:    [e.g., pnpm test -- --coverage]
Single:  [e.g., pnpm vitest run path/to/file.test.ts]
Lint:    [e.g., pnpm lint]
Types:   [e.g., pnpm typecheck]
```

## Project Structure
```text
src/           -> Application source code
tests/         -> Unit and integration tests
spec/          -> Approved specs, capability maps, and delta specs
tasks/         -> Technical plans (plan.md) and task checklists (todo.md)
```

## Code Style
```ts
// Include 1 short real snippet showing expected error handling, typing, or API style
```
- [Only list project conventions not already enforced by ESLint/Prettier/Ruff/etc.]

## Testing Strategy
- Framework: [e.g., Vitest / Playwright / Pytest]
- Coverage: Happy paths, validation failures, auth/security cases, and every `EC-*` edge case in `spec/`.
- Levels: Unit tests for domain logic; integration tests for API/DB boundaries; E2E for critical user flows.

## Boundaries
- **Always:** Read `AGENTS.md` and active `spec/` before editing; run tests and lint before finishing; update specs if design realities change.
- **Ask first:** Database schema changes, adding dependencies, changing CI/CD config, modifying auth/security middleware or public API contracts.
- **Never:** Commit secrets or `.env` files, edit vendor/generated directories (`node_modules/`, `dist/`), or delete/skip failing tests without approval.
