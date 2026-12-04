# Capability Map Template (`spec/capability-map.md`)

Use Phase 0 **only** when one request bundles multiple independently testable capabilities. Save the approved map to `spec/capability-map.md`, then run `specify-feature` -> `design-and-tasks` -> `implement-spec` -> `verify-spec` per module in dependency order.

## Decomposition Rules

1. **Stable kebab-case module ids:** Chosen once (`identity`, `billing`, `notifications`), never renamed mid-initiative. Module specs live at `spec/SPEC-<module-id>.md`.
2. **Directed Acyclic Graph (DAG):** Dependencies point one way. If two modules require each other, merge them into one module.
3. **Provider owns boundary contracts:** If `billing` depends on `identity`, the public contract (events, APIs, types) is defined in `spec/SPEC-identity.md`.
4. **Gate the map first:** Stop for human approval of boundaries and build order before drafting any `spec/SPEC-<module-id>.md`.

## Template

```markdown
# Capability Map: [Initiative Name]

Status: draft
Inherits: AGENTS.md[, .specify/constitution.md]

## Overview
[1–2 sentences describing the overall initiative and why it decomposes into these capabilities.]

## Modules

| Module ID | Responsibility | Depends On | Spec File | Status |
|---|---|---|---|---|
| [identity] | [Accounts, sessions, auth tokens] | — | `spec/SPEC-identity.md` | pending |
| [billing] | [Plans, invoices, payment webhooks] | identity | `spec/SPEC-billing.md` | pending |
| [notifications] | [Email & webhook fan-out] | identity | `spec/SPEC-notifications.md` | pending |

## Build Order
1. `[identity]` *(no dependencies — builds first)*
2. `[billing]`, `[notifications]` *(can proceed in parallel after identity)*

## Deferred Capabilities (V2+)
- **[reporting]:** [Usage analytics dashboards — deferred until billing & notifications ship.]
```
