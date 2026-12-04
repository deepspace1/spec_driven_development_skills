---
name: evolve-spec
description: >-
  Manages brownfield changes to already-shipped features using OpenSpec-style
  change proposals and delta specifications. Use when modifying existing
  behavior, adding incremental capabilities to a shipped spec, promoting
  deferred V2 items, deprecating requirements, or archiving verified changes
  back into canonical specs. Do NOT use for brand-new greenfield features with
  no existing spec (use specify-feature) or trivial 1-to-2-file typo fixes.
license: MIT
compatibility: >-
  Designed for Antigravity, Claude Code, Cursor, Codex, and Gemini CLI
  (AgentSkills.io standard)
metadata:
  author: "Harsh Kumar"
  version: "1.0.0"
  category: "spec-driven-development"
---

# Evolve Spec

## Overview

Evolve shipped systems cleanly without rewriting entire specs or letting canonical specs rot after v1. Inspired by OpenSpec's change-folder workflow, `evolve-spec` isolates each brownfield modification inside `spec/changes/<change-slug>/` (`proposal.md` + delta `spec.md`), runs it through the exact same gated pipeline (`design-and-tasks` -> `implement-spec` -> `verify-spec`), and then **archives** the verified change by folding deltas back into the canonical `spec/SPEC*.md` and bumping its version.

Canonical specs (`spec/SPEC*.md`) always describe the **current shipped system**; change folders describe **proposed or in-flight transitions**.

## When to Use

- Modifying, extending, or deprecating requirements on an already-shipped feature
- Promoting an item from `## Out of Scope (Deferred — V2 Backlog)` into active delivery
- Swapping infrastructure, storage engines, auth flows, or public API contracts on a live module
- Archiving a verified change (`Status: verified` from `verify-spec`) back into `spec/SPEC*.md`

**When NOT to use:**
- Brand-new greenfield features or multi-capability initiatives with no existing spec (use `specify-feature`)
- Trivial `<= 1–2` file bugfixes that restore already-specified behavior without changing contracts
- Directly editing a shipped `spec/SPEC*.md` *before* the change is implemented and verified

## The Brownfield Evolution Lifecycle

```text
INSPECT CANONICAL SPEC ──→ PROPOSAL + DELTA SPEC (spec/changes/<slug>/) ──→ HARD STOP: APPROVAL
                                                                                   │
ARCHIVE & FOLD BACK ◄──── verify-spec ◄──── implement-spec ◄──── design-and-tasks ◄┘
(bump V[N]->V[N+1] + move to spec/changes/archive/YYYY-MM-DD-<slug>/)
```

### Step 1: Inspect Canonical Spec & Current Code (Read-Only)

1. Read root `AGENTS.md` and `.specify/constitution.md` (if present).
2. Read the target canonical spec (`spec/SPEC.md` or `spec/SPEC-<module-id>.md`), plus `spec/capability-map.md` if present.
3. Inspect the affected existing code paths read-only so your baseline reflects reality, not memory.
   - *Legacy brownfield note:* If changing a legacy feature that shipped before SDD existed (no `spec/SPEC*.md` yet), document the observed current behavior under `## Brownfield Baseline` inside `proposal.md` — never invent unverified claims.
4. Surface `ASSUMPTIONS I'M MAKING:` and run at most **5 clarifying questions** (with `(Recommended)` defaults) if blast radius, backwards compatibility, or migration strategy is ambiguous. Tag any unresolved questions as `[NEEDS CLARIFICATION: ...]`.

### Step 2: Create Change Proposal & Delta Spec

Create a dedicated, kebab-case folder `spec/changes/<change-slug>/` containing two files from [delta-spec-template.md](./references/delta-spec-template.md) (**one change per slug**):

1. **`spec/changes/<change-slug>/proposal.md`** — *Why, Blast Radius & Migration*:
   - Problem / trigger (or promoted V2 item)
   - Target canonical spec(s) (`spec/SPEC*.md`) and current version (`V[N]`)
   - Migration / backwards-compatibility impact and explicit rollback strategy
   - Non-goals (what explicitly stays unchanged)
2. **`spec/changes/<change-slug>/spec.md`** — *Delta Requirements* (`Status: proposed`):
   - `## ADDED Requirements` — new `REQ-*` IDs continuing sequentially from the canonical spec, written in EARS syntax
   - `## MODIFIED Requirements` — existing `REQ-*` IDs showing `Before:` (quoted from canonical spec) and `After:` (new EARS requirement)
   - `## REMOVED Requirements` — deprecated `REQ-*` IDs + migration/sunset note
   - `## Edge Cases & Failure Modes (Added / Modified)` — new or updated `EC-*` entries (including data migration, dual-write/backfill, backwards compatibility, and rollback edge cases)
   - `## Success Criteria` — `AC-*` proving the new behavior AND explicit **regression `AC-*`** proving untouched canonical behavior remains intact
   - `## Boundary Deltas` — only deltas from the canonical spec / `AGENTS.md` (everything else inherits)

### Step 3: HARD STOP for Human Approval

Once `proposal.md` and `spec.md` are saved under `spec/changes/<change-slug>/`:
1. Summarize the delta (`ADDED` / `MODIFIED` / `REMOVED` requirements, `EC-*`, migration & rollback risks, and any `[NEEDS CLARIFICATION]` markers).
2. Ask the human to approve (`Status: approved`) or request changes.
3. **STOP YOUR TURN IMMEDIATELY.** Do NOT run `design-and-tasks` or edit code in this turn.

### Step 4: Downstream Gated Execution

After human approval (`Status: approved` and zero `[NEEDS CLARIFICATION]`):
- **`design-and-tasks`:** Reads `spec/changes/<change-slug>/spec.md` + canonical `spec/SPEC*.md` to produce `tasks/plan.md` and `tasks/todo.md`.
- **`implement-spec`:** Executes tasks via TDD, including migration and regression tests.
- **`verify-spec`:** Audits `delta spec <-> plan <-> tasks <-> git diff`, runs all fresh gates, and issues `Status: verified` before archive is allowed.

### Step 5: Archive & Fold-Back (After `verify-spec` Passes)

Run this step **ONLY** after `verify-spec` returns `Status: verified` with zero `CRITICAL`/`HIGH` drift:

1. **Fold deltas into canonical `spec/SPEC*.md`:**
   - Append `## ADDED` requirements, `EC-*`, `AC-*`, and boundary updates.
   - Replace `## MODIFIED` requirements and `EC-*` entries with their verified `After:` versions.
   - Remove or mark deprecated `## REMOVED` requirements, and remove any promoted item from `## Out of Scope (Deferred — V2 Backlog)`.
2. **Bump version & record history:** Increment the canonical spec title version (`V1` -> `V2`) and add a one-line entry under `## Change History` linking the archived change.
3. **Mark & move change folder:** Set `Status: archived` (with verification date and commit SHA) in `spec/changes/<change-slug>/spec.md`, then move `spec/changes/<change-slug>/` to `spec/changes/archive/YYYY-MM-DD-<change-slug>/`.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll just edit `spec/SPEC.md` directly for this change" | Editing the canonical spec pre-ship blurs shipped truth with unverified proposals and hides the diff from reviewers. Use `spec/changes/<slug>/` until verified. |
| "It's an existing feature, I don't need a delta spec" | Brownfield assumptions cause regressions and broken migrations. A small delta spec surfaces blast radius and regression `AC-*` up front. |
| "I'll bundle three unrelated tweaks into one change folder" | Bundled deltas stall in review and cannot be rolled back cleanly. Keep one change per `<change-slug>`. |
| "Code shipped, we can skip archiving the delta" | Unarchived deltas leave `spec/SPEC*.md` permanently stale — the exact *Spec-First* trap. Always fold back and archive after `verify-spec`. |
| "I'll archive the delta before `verify-spec` finishes" | Premature fold-back pollutes canonical truth with unverified behavior. Archive only after `Status: verified`. |

## Red Flags

- Directly mutating a shipped `spec/SPEC*.md` before `verify-spec` passes
- Skipping `Before:` vs. `After:` in `## MODIFIED Requirements` or omitting regression `AC-*`
- Omitting migration, backfill, or rollback `EC-*` cases on schema/contract changes
- Archiving a change folder that still has `Status: proposed` or unverified tasks
- Writing code or invoking `design-and-tasks` in the same turn as drafting the delta spec

## Verification

### Pre-Implementation Gate (Before `design-and-tasks`)
- [ ] `spec/changes/<change-slug>/proposal.md` and `spec.md` exist for a single cohesive change
- [ ] Zero `[NEEDS CLARIFICATION]` markers remain; EARS syntax used for all `ADDED` and `MODIFIED` requirements
- [ ] Migration/rollback strategy and regression `AC-*` are explicit
- [ ] Human approved the delta spec (`Status: approved`) in a later turn

### Post-Verify Archive Gate (After `verify-spec` passes)
- [ ] `verify-spec` reported `Status: verified` with fresh test/lint/audit evidence
- [ ] Canonical `spec/SPEC*.md` reflects all `ADDED`, `MODIFIED`, and `REMOVED` deltas and promoted V2 items were cleared from Deferred
- [ ] Canonical spec version bumped (`V[N]` -> `V[N+1]`) with `## Change History` updated
- [ ] `spec/changes/<change-slug>/spec.md` marked `Status: archived` and moved to `spec/changes/archive/YYYY-MM-DD-<change-slug>/`
