# Changelog

All notable changes to the Spec-Driven Development Skills pack are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-04

### Added
- **6-skill Spec-Driven Development pipeline** compliant with the [AgentSkills.io](https://agentskills.io/specification) specification and Agensi.io packaging rules:
  - `create-agents-md` — creates a lean root `AGENTS.md` and optional `.specify/constitution.md`
  - `specify-feature` — scope gate, interactive clarification loop, EARS requirements (`REQ-*`, `AC-*`, `EC-*`), and 5-pillar edge-case checklist
  - `design-and-tasks` — component architecture, API/DB contracts, test traceability matrix, and self-contained atomic tasks (`tasks/plan.md` + `tasks/todo.md`)
  - `implement-spec` — vertical-slice Red-Green-Refactor TDD execution with a strict No Silent Drift rule
  - `verify-spec` — read-only cross-artifact audit plus fresh test, typecheck, lint, build, and secret/SAST verification gate
  - `evolve-spec` — brownfield delta specs (`ADDED` / `MODIFIED` / `REMOVED`) and archive fold-back into canonical specs
- Progressive disclosure `references/` templates and `evals/evals.json` suites for every skill.
- Cross-tool installer (`install.sh`) supporting Antigravity, Claude Code, Cursor, Codex, Gemini CLI, `--all`, `--project`, `--link`, and `--uninstall`.
- Validation (`scripts/validate_skills.py`) and packaging (`scripts/package_skills.py`) scripts plus GitHub Actions CI (`.github/workflows/validate.yml`).
- Complete end-to-end worked example in `examples/user-login-walkthrough/`.
- `LICENSE` (MIT), `CONTRIBUTING.md`, `CHANGELOG.md`, and streamlined `HOW_TO_USE.md` prompt cheat sheet.
