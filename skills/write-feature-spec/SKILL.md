---
name: write-feature-spec
description: >-
  Creates specs before coding. Use when starting a new project, feature, or significant change and
  no specification exists yet. Use when drafting a PRD or requirements document with objectives,
  edge cases, and scope, or when requirements are unclear, ambiguous, or only exist as a vague
  idea. Use when a single requirement spans several independently testable capabilities and needs
  decomposing into a capability map of modules before specifying. Use when evolving a shipped
  spec — scoping a V1, deferring ideas to a V2 backlog, or writing a follow-up delta spec for a
  change to an existing feature.
---

# Write Feature Spec

## Overview

Write a structured specification before writing any code. The spec is the shared source of truth between you and the human engineer — it defines what we're building, why, every edge case we must handle, and how we'll know it's done. Code without a spec is guessing.

## When to Use

- Starting a new project or feature (for example, *"build login"*)
- Requirements are ambiguous or incomplete
- The change touches multiple files or modules
- You're about to make an architectural decision
- The task would take more than 30 minutes to implement

**When NOT to use:** Single-line fixes, typo corrections, or changes where requirements are unambiguous and self-contained.

## The Gated Workflow

Spec-driven development has four phases, preceded by a scope check (Phase 0) that activates only when one request bundles several independently testable capabilities. Do not advance to the next phase until the current one is validated.

```text
SPECIFY ──→ PLAN ──→ TASKS ──→ IMPLEMENT ──→ VERIFY
   │          │        │           │            │
   ▼          ▼        ▼           ▼            ▼
 Human      Human    Human       Human        Fresh
 reviews    reviews  reviews     reviews      proof
```

### Phase 0: Scope Check

Most requests describe one capability. If this one does, skip this phase and go straight to Specify — Phase 0 exists for the exception, not the rule, and it puts no hierarchy on single-capability features.

**Detection.** Decompose before specifying when a single requirement bundles several independently testable capabilities:

- The requirement names distinct capabilities with their own consumers or data (e.g. identity, billing, notifications, reporting)
- Acceptance criteria cluster into groups that could ship and be verified separately
- One capability could be cut or replaced without rewriting the others' requirements

**Propose a capability map before writing any spec.** Small and reviewable — a module table plus a build order, not a project plan:

```markdown
# Capability Map: [Initiative Name]

| Module id | Responsibility | Depends on |
|---|---|---|
| identity | Accounts, sessions, SSO | — |
| billing | Plans, invoices, payments | identity |
| notifications | Email and webhook fan-out | identity |
| reporting | Usage dashboards | billing, notifications |

Build order: identity → billing, notifications → reporting
```

- **Stable module ids.** Kebab-case, chosen once, never renamed mid-initiative. Specs, plans, and downstream tasks select work by these ids instead of guessing which spec is active.
- **Dependency direction, no cycles.** Arrows point one way. If two modules each need the other, they are one module.
- **Interfaces live at the boundary.** The map records that `billing` depends on `identity`; the contract between them belongs in the provider module's spec.

**The map is gated like every phase.** The human reviews module boundaries, dependency direction, and build order before any module spec is written. Getting the map wrong is expensive; reviewing ten lines is not.

**Then recurse per module.** Run Specify → Plan → Tasks → Implement → Verify for each module in dependency order. Save the approved map as `spec/capability-map.md` and each module's spec alongside it in `spec/`, named by module id (`spec/SPEC-identity.md`, `spec/SPEC-billing.md`) so the root stays uncluttered — the map, not filename guessing, is the index of what exists.

### Phase 1: Specify

Start by reading `AGENTS.md` (if it exists; if missing on a new project, suggest running `create-agents-md`) and inspecting relevant existing code read-only. Ask the human clarifying questions until requirements are concrete.

**Surface assumptions immediately.** Before writing any spec content, list what you're assuming:

```text
ASSUMPTIONS I'M MAKING:
1. This is a web application (not native mobile)
2. Authentication uses session-based cookies (not JWT)
3. The database is PostgreSQL (based on existing Prisma schema)
4. We're targeting modern browsers only (no IE11)
→ Correct me now or I'll proceed with these.
```

Don't silently fill in ambiguous requirements. The spec's entire purpose is to surface misunderstandings *before* code gets written — assumptions are the most dangerous form of misunderstanding.

**Write a spec document covering these core areas (plus explicit Edge Cases):**

1. **Objective & Flows** — What are we building and why? Who is the user? Happy path and key failure paths.
2. **Commands** — Full executable commands with flags, not just tool names (inherit from `AGENTS.md` or define if missing).
   ```text
   Build: npm run build
   Test: npm test -- --coverage
   Lint: npm run lint -- --fix
   Dev: npm run dev
   ```
3. **Project Structure** — Where source code, tests, and specs live.
   ```text
   src/           → Application source code
   src/components → React components
   src/lib        → Shared utilities
   tests/         → Unit and integration tests
   e2e/           → End-to-end tests
   spec/          → Specifications
   ```
4. **Code Style** — One real code snippet showing expected style beats three paragraphs describing it.
5. **Testing Strategy** — Framework, test locations, coverage expectations, which test levels (unit/integration/E2E) cover which concerns.
6. **Boundaries** — Three-tier system:
   - **Always do:** Run tests before finishing, validate inputs, follow naming conventions
   - **Ask first:** Database schema changes, adding dependencies, changing CI/auth config
   - **Never do:** Commit secrets, edit vendor directories, remove or weaken failing tests without approval
7. **Edge Cases & Failure Modes (`EC-*`)** — Every non-trivial input boundary, auth/security threat, concurrency/double-submit race, state mismatch, and infra failure the feature must survive.

**Spec template:**

```markdown
# Spec: [Project/Feature Name] — V[N]

Status: draft

## Objective
[What we're building and why. User stories, happy path, and failure paths.]

## Tech Stack
[Framework, language, key dependencies with versions]

## Commands
[Build, test, lint, dev — full commands]

## Project Structure
[Directory layout with descriptions]

## Code Style
[Example snippet + key conventions]

## Testing Strategy
[Framework, test locations, coverage requirements, test levels]

## Edge Cases & Failure Modes
| ID | Category | Scenario | Expected Behavior |
|---|---|---|---|
| EC-1 | Input | [e.g. Empty/whitespace or uppercase email] | [e.g. Normalize email; return 400 if empty] |
| EC-2 | Auth/Security | [e.g. Wrong password / unknown user] | [e.g. Generic 401 "Invalid credentials"; no user enumeration] |
| EC-3 | Rate/Abuse | [e.g. N failed attempts] | [e.g. 429 Too Many Requests with Retry-After] |
| EC-4 | Concurrency | [e.g. Double submit / duplicate request] | [e.g. Disable submit while pending; idempotent backend] |
| EC-5 | Infra/Error | [e.g. DB or upstream timeout] | [e.g. Safe 500 without stack trace; structured log] |

## Boundaries
- Always: [...]
- Ask first: [...]
- Never: [...]

## Success Criteria
[Specific, testable conditions (`AC-1`, `AC-2`, ...) — including that all `EC-*` cases have passing tests]

## Out of Scope (Deferred)
[Ideas explicitly excluded from this version — the V2 backlog. One line each: what, and why it's deferred.]

## Open Questions
[Anything unresolved that needs human input]
```

**External spec tools:** This workflow is format-agnostic. If the project already uses OpenSpec or another specification system, keep that system's artifact format and storage conventions instead of creating a duplicate `SPEC.md`. This skill owns the clarification, content, and approval gates; the external tool owns how the approved spec is represented.

**Reframe instructions as success criteria.** When receiving vague requirements, translate them into concrete conditions:

```text
REQUIREMENT: "Make the dashboard faster"

REFRAMED SUCCESS CRITERIA:
- Dashboard LCP < 2.5s on 4G connection
- Initial data load completes in < 500ms
- No layout shift during load (CLS < 0.1)
→ Are these the right targets?
```

This lets you loop, retry, and problem-solve toward a clear goal rather than guessing what "faster" means.

**Save location:** Save single-feature or project specs under `spec/SPEC.md` (or `spec/SPEC-<feature-slug>.md` when a repo already has multiple specs, or `spec/SPEC-<module-id>.md` when using a capability map).

**Stop after writing the spec (CRITICAL).** Once the spec is saved:

1. Summarize it and list any Open Questions.
2. Ask the human to approve it or request changes.
3. **STOP YOUR TURN IMMEDIATELY.** Do NOT start Phase 2, invoke `plan-and-break-tasks`, or write code in this turn. Planning starts only after the human approves the spec in a later turn.

## Downstream Phases (Next Skills After Approval)

- **Phase 2 & 3 (Plan & Tasks):** Invoke `plan-and-break-tasks` -> produces `tasks/plan.md` and `tasks/todo.md`, then stops for human approval.
- **Phase 4 (Implement):** Invoke `implement-from-spec` -> executes one task at a time with real happy-path and edge-case tests.
- **Phase 5 (Verify):** Invoke `verify-spec-done` -> runs fresh tests/lint/build and verifies every `AC-*` and `EC-*`.

## Keeping the Spec Alive

The spec is a living document, not a one-time artifact:

- **Update when decisions change** — If you discover the data model needs to change, update the spec first, then implement.
- **Update when scope changes** — Features added or cut should be reflected in the spec.
- **Commit the spec** — The spec belongs in version control alongside the code.
- **Reference the spec in PRs** — Link back to the spec section that each PR implements.

## Spec Evolution: V1 Scoping and Follow-Up Changes

A spec describes one version of the work. New ideas and post-ship changes don't expand it — they queue behind it.

### Scope each version explicitly

Label the spec with the version it describes, in the title (`# Spec: Invoice Pipeline — V1`). When a shipped delta is folded back in, bump the version — the label always states which version of the system the spec describes, and makes "that's a V2 idea" an objective call rather than a judgment made mid-build.

During Specify, ideas that won't make this version go under **Out of Scope (Deferred)** — captured, not lost. This makes the V1 boundary enforceable: during implementation, anything not in the spec's requirements is out, even if it's written in the same file under Deferred. When an idea arrives mid-build, park it in the Deferred list and keep going; re-scoping happens between versions, not during one.

### Follow-up changes get a delta spec

Once a spec has shipped, a new requirement — swapping the storage engine, replacing a manual step with OCR, promoting a deferred V2 item — gets its own small spec rather than a hand-edit of the shipped one. A delta spec covers only what changes:

```markdown
# Spec Delta: [Change Name]

Status: proposed

## Objective
[The change and why. Which deferred item or new requirement this implements.]

## Current Behavior
[What exists today — link the relevant section of the original spec.]

## New Behavior
[What will be true after the change.]

## Edge Cases & Failure Modes
[New or modified `EC-*` cases introduced by this change.]

## Success Criteria
[Specific, testable conditions — including what must NOT change.]

## Boundaries
[Only deltas from the original spec's boundaries; everything else inherits.]
```

Save it alongside the original (e.g. `spec/SPEC-postgres-migration.md` next to `spec/SPEC.md`) and run it through the same gated workflow: human review, then `plan-and-break-tasks`, `implement-from-spec`, and `verify-spec-done`. Keep one change per delta spec — that keeps each plan/build cycle small and reviewable.

After the change ships, fold the outcome into the original spec (per Keeping the Spec Alive) so it stays the source of truth for what exists, bump its version (`V1` -> `V2`), and mark the delta implemented by changing its `Status:` line to `Status: implemented`. The original spec always describes the current system; delta specs describe transitions.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "This is simple, I don't need a spec" | Simple tasks don't need *long* specs, but they still need acceptance criteria. A two-line spec is fine. |
| "I'll write the spec after I code it" | That's documentation, not specification. The spec's value is in forcing clarity *before* code. |
| "The spec will slow us down" | A 15-minute spec prevents hours of rework. Waterfall in 15 minutes beats debugging in 15 hours. |
| "Requirements will change anyway" | That's why the spec is a living document. An outdated spec is still better than no spec. |
| "The user knows what they want" | Even clear requests have implicit assumptions. The spec surfaces those assumptions. |
| "This idea is good, I'll fold it into the current spec" | Mid-build scope growth is how V1 slips. Park it under Out of Scope (Deferred) — captured without expanding the current cycle. |
| "The feature already has a spec, I'll just edit it for the change" | A shipped spec describes what exists. A delta spec keeps the change reviewable on its own; the original gets updated after the change ships, not before. |
| "It's one big feature; splitting it is overhead" | If acceptance criteria cluster into independently testable groups, a monolithic spec forces every downstream task to reason over the whole contract. A ten-line capability map is the cheap alternative. |
| "I'll decompose during planning" | Planning slices tasks within a spec. By then the oversized artifact already exists — module boundaries and dependency direction must be decided before the spec is written, not after. |

## Red Flags

- Starting to write code without any written requirements
- Asking "should I just start building?" before clarifying what "done" means
- Implementing features not mentioned in any spec or task list
- Making architectural decisions without documenting them
- Skipping the spec because "it's obvious what to build"
- Skipping edge cases (`EC-*`) and specifying only the happy path
- V1 requirements growing mid-implementation as new ideas get written straight into the spec
- Changing a shipped feature with no spec for the change because "the feature already has one"
- Writing the spec and starting the plan or code in the same turn
- One spec whose requirements span several independently testable capabilities
- Module boundaries or build order decided implicitly during implementation because no capability map was approved up front

## Verification

Before proceeding to `plan-and-break-tasks`, confirm:

- [ ] The spec covers all core areas (full spec: Objective, Tech Stack, Commands, Project Structure, Code Style, Testing Strategy, Edge Cases, Boundaries, Success Criteria, Out of Scope; delta spec: Objective, Current Behavior, New Behavior, Edge Cases, Success Criteria, Boundary deltas)
- [ ] The human has reviewed and approved the spec
- [ ] The turn ended after saving the spec; approval came in a later turn
- [ ] Success criteria and edge cases (`EC-*`) are specific and testable
- [ ] Boundaries (`Always` / `Ask first` / `Never`) are defined
- [ ] The spec is saved to a file in the repository (`spec/`)
- [ ] Ideas cut from this version are captured under `Out of Scope (Deferred)`, not silently dropped or silently included
- [ ] If this is a change to a shipped spec, it is a delta spec referencing the original, not a rewrite of it
- [ ] If the request bundles several independently testable capabilities, a capability map (`spec/capability-map.md`) was approved before any module spec was written
- [ ] Every module spec traces to a module id in the approved map
