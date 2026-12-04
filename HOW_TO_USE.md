# How to Use These Skills (Quick Guide)

## 1. Install Once (Use in Any Project)

```bash
./install.sh --antigravity   # For Antigravity (all projects)
# or ./install.sh --claude   # For Claude Code (all projects)
# or ./install.sh --both     # For both
```

---

## 2. How to Build Any Project

### Once at the start of a new project
> **You:** `Use create-agents-md to create AGENTS.md for this project.`

AI checks your repo (or asks your stack), creates `AGENTS.md` with your commands & rules, and waits for your okay.

### For every feature (Repeat this loop)

1. **Specify** — *"What are we building + edge cases?"*
   > **You:** `Use write-feature-spec for <feature>.`
   - AI creates `spec/SPEC.md` and **stops**. Review it and reply `approved` (or ask for edits).

2. **Plan & Tasks** — *"How will we build it?"*
   > **You:** `Approved. Run plan-and-break-tasks.`
   - AI creates `tasks/plan.md` and `tasks/todo.md` and **stops**. Review it and reply `approved`.

3. **Implement + Test** — *"Build it step-by-step."*
   > **You:** `Approved. Run implement-from-spec.`
   - AI builds each task in order and writes tests for happy paths + every edge case.

4. **Verify** — *"Prove everything works."*
   > **You:** `Run verify-spec-done.`
   - AI runs all tests, typecheck, lint, and build, and shows a pass/fail table for every requirement.

---

## 3. Quick Example: Building "Login"

1. **You:** `Use write-feature-spec to plan user login.`
   - **AI:** Lists assumptions (e.g., session cookies, PostgreSQL), asks 2–3 quick questions, saves `spec/SPEC.md` (with edge cases like wrong password, rate limit, double submit), and **stops**.
2. **You:** `Approved. Now run plan-and-break-tasks.`
   - **AI:** Maps exact files, API errors (`400/401/429`), and test cases into `tasks/plan.md` + `tasks/todo.md`, and **stops**.
3. **You:** `Approved. Run implement-from-spec.`
   - **AI:** Builds `T-1`, `T-2`, `T-3` one by one with unit + integration tests for every edge case.
4. **You:** `Run verify-spec-done.`
   - **AI:** Runs the full test suite, lint, and build fresh and confirms all acceptance criteria pass.

---

## 4. Changing an Existing Feature Later?
> **You:** `Use write-feature-spec to add Google OAuth to login.`

AI creates a small delta spec (`spec/SPEC-google-oauth.md`), then you follow the same **Plan -> Implement -> Verify** steps.
