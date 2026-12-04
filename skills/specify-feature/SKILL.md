---
name: specify-feature
description: >-
  Creates structured, testable feature specifications and capability maps before
  planning or coding. Use when starting a new product or feature, decomposing a
  multi-capability requirement into modules, clarifying ambiguous ideas into
  EARS requirements (REQ-*, AC-*, EC-*), or scoping V1 vs. deferred V2 backlog.
  Do NOT use for trivial 1-to-2-file bugfixes, setting up root AGENTS.md (use
  create-agents-md), or modifying an already-shipped feature spec (use
  evolve-spec).
license: MIT
compatibility: >-
  Designed for Antigravity, Claude Code, Cursor, Codex, and Gemini CLI
  (AgentSkills.io standard)
metadata:
  author: "Harsh Kumar"
  version: "1.0.0"
  category: "spec-driven-development"
---

# Specify Feature

## Overview

Write a clear, testable specification (*what* and *why*, never *how*) before planning or coding. The spec is the shared contract between you and the human engineer — it surfaces hidden assumptions, turns vague wishes into EARS requirements (`REQ-*`), measurable acceptance criteria (`AC-*`), and failure-mode edge cases (`EC-*`), and draws a hard V1 boundary.

Feature specs **inherit** repo-wide tech stack, commands, project structure, and code style from root `AGENTS.md` (and `.specify/constitution.md` if present). Do NOT duplicate `AGENTS.md` boilerplate inside every feature spec.

## When to Use

- Starting a new product, feature, or multi-file capability with no existing spec
- Requirements are ambiguous, incomplete, or phrased as vague goals (*"make it fast"*)
- A request spans multiple independently testable capabilities that need a capability map
- You need an explicit V1 scope and `Out of Scope (Deferred)` V2 backlog

**When NOT to use (Fast-Path & Sibling Boundaries):**
- **Trivial Fast-Path:** Skip full SDD ceremony for `<= 1–2` file bugfixes, typo corrections, or self-contained config tweaks with unambiguous requirements and low risk. Match artifact weight to risk.
- **Project setup:** Use `create-agents-md` to create or update root `AGENTS.md` / `.specify/constitution.md`.
- **Shipped feature changes:** Use `evolve-spec` for delta specs on already-shipped features.
- **Technical plan & tasks:** Use `design-and-tasks` only *after* the spec is approved.

## The Gated Workflow

```text
PHASE 0: SCOPE GATE (multi-capability only)
   │  (skip if single capability -> spec/capability-map.md + HUMAN APPROVAL)
   ▼
PHASE 1: SPECIFY (Assumptions -> Max-5 Clarify -> EARS + 5-Pillar EC -> Draft spec/SPEC*.md)
   │
   ▼
HARD STOP: HUMAN APPROVAL (`Status: approved`, 0 [NEEDS CLARIFICATION])
   │
   ▼
Downstream: design-and-tasks ──→ implement-spec ──→ verify-spec
```

### Phase 0: Scope Gate (Multi-Capability Only)

Most requests describe one capability — skip Phase 0 and go straight to Phase 1. Activate Phase 0 ONLY when one request bundles multiple independently testable capabilities with distinct consumers or data (e.g., `identity`, `billing`, `notifications`, `reporting`), or when one capability could be cut without rewriting the others.

Use [capability-map-template.md](./references/capability-map-template.md) to propose a small, reviewable map:

- **Stable kebab-case module ids:** Chosen once (`identity`, `billing`) so downstream specs and tasks select work deterministically.
- **Acyclic dependency order:** Arrows point one way; cycles mean two modules belong together.
- **Boundary contracts:** The provider module's spec owns the interface contract between dependent modules.
- **HARD STOP:** Save `spec/capability-map.md` and pause for human approval of module boundaries and build order BEFORE writing any `spec/SPEC-<module-id>.md`. Then run Specify -> Plan -> Tasks -> Implement -> Verify per module in dependency order.

### Phase 1: Specify

#### 1. Read Context (Read-Only)
Read root `AGENTS.md` (if missing on a new repo, suggest running `create-agents-md` first), `.specify/constitution.md` (if present), `spec/capability-map.md` (if multi-module), and relevant existing code read-only.

#### 2. Surface Assumptions Immediately
Before drafting requirements, list what you inferred or are assuming:

```text
ASSUMPTIONS I'M MAKING:
1. Actor & entry point: <e.g., Authenticated web user via REST API>
2. Auth/tenancy: <e.g., Session cookie; single-tenant or tenant_id from session>
3. Scope boundary: <e.g., Email/password only; OAuth deferred to V2>
4. Target artifact: <e.g., spec/SPEC.md or spec/SPEC-auth.md>
-> Correct me now or I'll proceed with these.
```

#### 3. Interactive Clarify Loop (Max 5 Questions)
Scan for ambiguity across 6 dimensions: **Scope/Non-Goals**, **Data Model/Entities**, **UX/Flows**, **NFRs (latency/scale)**, **Integrations**, and **Failure Modes/Security**.

- Ask at most **5 high-impact questions** per round, each with concise options and a `(Recommended)` default so the user can confirm quickly.
- Log resolved answers in `## Clarifications` (`Q:` / `A:`).
- Tag any still-unresolved ambiguity inline as `[NEEDS CLARIFICATION: <specific question>]`. A spec CANNOT move to `Status: approved` or enter `design-and-tasks` while any `[NEEDS CLARIFICATION]` marker remains.

#### 4. Write EARS Requirements, Acceptance Criteria & Edge Cases
Use [spec-template.md](./references/spec-template.md) and [edge-case-checklist.md](./references/edge-case-checklist.md).

Write every functional and non-functional requirement (`REQ-1`, `REQ-2`, ...) using the **EARS 5 patterns**:
1. **Ubiquitous:** `The <system> shall <response>.`
2. **Event-driven:** `WHEN <trigger>, the <system> shall <response>.`
3. **State-driven:** `WHILE <state>, the <system> shall <response>.`
4. **Optional feature:** `WHERE <feature is enabled>, the <system> shall <response>.`
5. **Unwanted behavior:** `IF <unwanted condition>, THEN the <system> shall <mitigation>.`

Enforce the **"Unit Tests for English" Rubric** & **5-Pillar Edge-Case Checklist** (`edge-case-checklist.md`):
- **Zero vague adjectives:** Replace *"fast"*, *"scalable"*, *"robust"*, *"intuitive"*, *"secure"* with measurable targets (`p95 < 250ms`, `429 Retry-After`, `Argon2id`).
- **5 Edge-Case Pillars (`EC-*`):** Cover Data Validation & Boundaries, Security & Least Privilege, Concurrency & State, Idempotency & Failure Modes, and Observability.
- **Full traceability:** Every `REQ-*` maps to measurable `AC-*` acceptance criteria and `EC-*` failure cases.
- **Explicit V1 Boundary:** Park cut or future ideas in `## Out of Scope (Deferred)` with one line each (what + why deferred).
- **Save location:** Save as `spec/SPEC.md` (single-feature project), `spec/SPEC-<feature-slug>.md` (multi-spec repo), or `spec/SPEC-<module-id>.md` (capability map), starting with `Status: draft` and `V1`.

### HARD STOP Before Planning (CRITICAL)

Once the spec is saved:
1. Summarize key `REQ-*`, `EC-*`, `Out of Scope (Deferred)`, and any remaining `[NEEDS CLARIFICATION]` items.
2. Ask the human to resolve open clarifications and approve (`Status: approved`).
3. **STOP YOUR TURN IMMEDIATELY.** Do NOT invoke `design-and-tasks`, create `tasks/plan.md`, or write implementation code in this turn.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll skip clarifying and pick reasonable defaults silently" | Unsurfaced assumptions become expensive rework. Ask up to 5 targeted questions with `(Recommended)` defaults and log `[NEEDS CLARIFICATION]`. |
| "I'll include Tech Stack, Commands, and Code Style in every spec" | Duplicating `AGENTS.md` in every spec causes drift and wastes context. Specs own *what & why*; `AGENTS.md` owns repo conventions. |
| "Writing 'fast and secure' is clear enough for now" | Unfalsifiable adjectives fail the "unit tests for English" rubric. Quantify SLOs, limits, and exact error behaviors with EARS syntax. |
| "This new idea is small, I'll fold it into V1 mid-draft" | Scope creep kills V1 delivery. Park it in `Out of Scope (Deferred)` and revisit in V2 via `evolve-spec`. |
| "The user's request is big, I'll split modules during planning" | Planning slices tasks inside a spec. Decompose multi-capability initiatives up front with `spec/capability-map.md`. |
| "The spec looks solid, I'll draft `tasks/plan.md` in the same turn" | Violates the Hard Stop gate. Wait for explicit human approval (`Status: approved`) in a later turn. |

## Red Flags

- Duplicating repo-wide `Commands`, `Project Structure`, or `Code Style` from `AGENTS.md` inside `spec/SPEC*.md`
- Requirements written without EARS patterns or containing vague words (*"fast"*, *"robust"*, *"user-friendly"*)
- Happy-path-only specs missing `EC-*` entries across security, concurrency, and idempotency
- Starting `design-and-tasks` or writing code while `[NEEDS CLARIFICATION]` markers remain or in the same turn as drafting
- Using `specify-feature` to modify an already-shipped feature instead of `evolve-spec`

## Verification

Before marking `Status: approved` and handing off to `design-and-tasks`:

- [ ] Fast-path check confirmed this is not a trivial `<= 1–2` file fix
- [ ] If multi-capability, `spec/capability-map.md` was approved first and this spec maps to one module id
- [ ] Zero `[NEEDS CLARIFICATION]` markers and zero items left in `## Open Questions`
- [ ] Every `REQ-*` uses valid EARS syntax with no vague adjectives, and maps to `AC-*` and `EC-*`
- [ ] All 5 edge-case pillars were checked in `edge-case-checklist.md`
- [ ] Repo-wide `AGENTS.md` boilerplate was NOT duplicated; `.specify/constitution.md` invariants (if any) are respected
- [ ] `Out of Scope (Deferred)` explicitly captures excluded V2 ideas
- [ ] Spec is saved under `spec/` and the human approved it in a subsequent turn
