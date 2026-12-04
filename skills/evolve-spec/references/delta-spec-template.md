# Delta Spec & Change Proposal Templates

Create one folder per change: `spec/changes/<change-slug>/` containing `proposal.md` and `spec.md`.

---

## 1. `spec/changes/<change-slug>/proposal.md`

```markdown
# Change Proposal: [Change Title]

Change Slug: [kebab-case-slug]
Target Canonical Spec(s): spec/SPEC.md (V[N])
Status: proposed
Promotes Deferred Item: [Optional — quote V2 item from Out of Scope, or "N/A"]

## Why / Context
[1–3 sentences explaining the trigger, user need, or technical driver for this change.]

## Brownfield Baseline *(only if no canonical spec existed prior to this change)*
[Observed current behavior verified from code/tests with `file#L..` references.]

## Blast Radius & Migration Impact
- **Affected Components / APIs:** [Endpoints, modules, UI views, or workers impacted]
- **Data / Schema Migration:** [None | additive migration + backfill steps + compatibility window]
- **Backwards Compatibility:** [Breaking vs. non-breaking; deprecation headers or dual-read plan]
- **Rollback Strategy:** [How to revert safely if production verification fails]

## Non-Goals (Explicitly Unchanged)
- [Behavior or contract in the canonical spec that MUST remain untouched]
```

---

## 2. `spec/changes/<change-slug>/spec.md`

```markdown
# Delta Spec: [Change Title]

Status: proposed
Canonical Spec: spec/SPEC.md (V[N]) -> Target V[N+1]
Inherits: AGENTS.md[, .specify/constitution.md]

## Clarifications
- **Q:** [Clarifying question on blast radius or compatibility]
  **A:** [Confirmed answer]
*(Zero `[NEEDS CLARIFICATION]` markers allowed before `Status: approved`.)*

## ADDED Requirements
*(New EARS requirements; continue sequential `REQ-*` numbering from the canonical spec.)*
- **REQ-[next]:** WHEN [event], the [system] shall [observable response].

## MODIFIED Requirements
*(Quote existing `REQ-*` before and state updated EARS requirement after.)*
- **REQ-[existing]:**
  - **Before:** [Exact current requirement from canonical spec]
  - **After:** WHEN [updated trigger/condition], the [system] shall [updated response].

## REMOVED Requirements
*(Requirements deprecated/deleted by this change, with caller migration note.)*
- **REQ-[old]:** Removed because [reason]. Migration path: [how callers/data transition]. *(Or "None.")*

## Edge Cases & Failure Modes (Added / Modified)
| ID | Change Type | Pillar | Scenario | Expected Behavior | Traces To |
|---|---|---|---|---|---|
| EC-[next] | Added | Data / Migration | [e.g., Legacy row missing new column during rollout] | [e.g., Fallback default or idempotent backfill; no 500] | REQ-[next] |
| EC-[existing] | Modified | Idempotency & Failure | [e.g., Upstream S3 timeout during upload] | [e.g., Retry 2x with backoff, else 503 + cleanup] | REQ-[existing] |

## Success Criteria (New + Regression)
- **AC-[next]:** [Testable pass/fail condition for new/modified behavior] *(verifies REQ-[next])*
- **AC-REG-1:** Existing canonical `AC-*` / `EC-*` not listed in `MODIFIED`/`REMOVED` continue to pass without regression.

## Boundary Deltas
*(Only changes to `Always` / `Ask first` / `Never` or SLOs relative to the canonical spec; everything else inherits.)*
- **Ask first:** [e.g., Running backfill script against production DB]
- **Never:** [e.g., Dropping legacy column before dual-read window closes]

## Open Questions
- [None — must be empty before setting `Status: approved`.]
```
