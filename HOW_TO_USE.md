# How to Use (Prompt Cheat Sheet)

Copy and paste these prompts into your AI coding chat in order. For installation and architecture details, see [README.md](./README.md) or browse the full [User Login Walkthrough](./examples/user-login-walkthrough/).

---

## Step 0 — Once Per Repository (`create-agents-md`)

```text
Use create-agents-md to set up AGENTS.md for this repository.
```

- **What happens:** The agent inspects your repo, lists `ASSUMPTIONS I'M MAKING`, writes a lean `AGENTS.md` (commands, structure, boundaries), and pauses for your review.
- **Reply:** `Approved` (or correct any wrong command/boundary).

---

## Step 1 — Specify Before Coding (`specify-feature`)

```text
Use specify-feature to spec <feature name or short goal>.
```

- **What happens:** Checks scope (creates `spec/capability-map.md` if multi-module), asks up to 5 clarifying questions, writes `spec/SPEC.md` with EARS requirements (`REQ-*`, `AC-*`, `EC-*`) and `Out of Scope`, then **HARD STOPs**.
- **Reply:** Answer any questions, review `spec/SPEC.md`, then reply `Approved`.

---

## Step 2 — Design & Shard Into Tasks (`design-and-tasks`)

```text
Approved. Run design-and-tasks.
```

- **What happens:** Reads the approved spec, writes `tasks/plan.md` (contracts, dependency graph, traceability matrix) and `tasks/todo.md` (atomic tasks `T001`, `T002`... of 5 files or fewer), then **HARD STOPs**.
- **Reply:** Review the plan and task list, then reply `Approved`.

---

## Step 3 — Implement Slice by Slice (`implement-spec`)

```text
Approved. Run implement-spec.
```

- **What happens:** Executes one task at a time in Red-Green-Refactor TDD order, testing happy paths and every `EC-*`. Stops if code uncovers a spec contradiction instead of silently drifting.
- **Tip (resuming or single task):** `Use implement-spec to complete T003 from tasks/todo.md.`

---

## Step 4 — Verify Before Shipping (`verify-spec`)

```text
Run verify-spec.
```

- **What happens:** Runs a read-only cross-artifact audit (`spec <-> plan <-> tasks <-> git diff`) plus fresh tests, typecheck, lint, build, and secret scan, then outputs a `VERIFIED` or `BLOCKED` report.

---

## Changing a Shipped Feature Later (`evolve-spec`)

```text
Use evolve-spec to <describe the change to an existing feature>.
```

- **What happens:** Creates `spec/changes/<change-slug>/proposal.md` and a delta `spec.md` (`ADDED` / `MODIFIED` / `REMOVED Requirements`), then flows through **Step 2 (`design-and-tasks`) -> Step 3 (`implement-spec`) -> Step 4 (`verify-spec`)** and archives the delta back into canonical `spec/SPEC*.md`.

---

## When to Skip the Full Pipeline

For trivial 1–2 file typo fixes or obvious single-line bugfixes with no contract or behavior change, skip the full SDD ceremony and fix directly with a targeted test.
