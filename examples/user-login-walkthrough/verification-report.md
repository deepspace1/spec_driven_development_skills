# Spec Verification Report: User Email/Password Login

- **Status:** `VERIFIED`
- **Spec:** [spec/SPEC.md](./spec/SPEC.md)
- **Plan:** [tasks/plan.md](./tasks/plan.md)
- **Tasks:** [tasks/todo.md](./tasks/todo.md)

> **Note:** This file is a sample verification report produced at the end of `verify-spec` in the walkthrough project (`Acme Portal`).

---

## 1. Cross-Artifact Audit (`spec <-> plan <-> tasks <-> diff`)

| Check | Findings | Severity |
| :--- | :--- | :--- |
| Unresolved `[NEEDS CLARIFICATION]` markers | None (`0` markers remaining in `spec/SPEC.md`) | Pass |
| `REQ-*` / `AC-*` / `EC-*` coverage in `plan.md` & `todo.md` | All 5 `REQ-*`, 5 `AC-*`, and 6 `EC-*` mapped to `T001`–`T005` | Pass |
| Unplanned scope or contract drift in `git diff` | All modified files match `T001`–`T005` file lists | Pass |
| `AGENTS.md` boundary compliance | Routes call `auth.service.ts` only; no direct repo imports | Pass |

**Drift Summary:** `0 CRITICAL`, `0 HIGH`, `0 MEDIUM`, `0 LOW`.

---

## 2. Fresh Quality Gate Execution

| Gate | Command | Exit Code | Verbatim Summary |
| :--- | :--- | :---: | :--- |
| **Test Suite** | `npm test -- --run` | `0` | `Test Files  5 passed (5)` / `Tests  24 passed (24)` |
| **Typecheck** | `npm run typecheck` | `0` | `tsc --noEmit` completed with `0` errors |
| **Lint** | `npm run lint` | `0` | `eslint src tests` — `0` errors, `0` warnings |
| **Build** | `npm run build` | `0` | `tsup` built server + client bundles cleanly |
| **Secret Scan** | `git diff main...HEAD \| rg -n "COOKIE_SECRET=\|BEGIN PRIVATE KEY"` | `1` (no matches) | `0` hardcoded secrets detected |

---

## 3. Requirement & Edge-Case Coverage Matrix

| ID | Verified Behavior | Code & Test Evidence |
| :--- | :--- | :--- |
| `REQ-1`, `AC-1` | Email trimmed/lowercased; 200 + `sessions` row + `sid` cookie | `src/modules/auth/login.schema.ts#L8-L14`, `tests/auth/login.route.test.ts#L22-L45` |
| `REQ-2`, `AC-5` | Lockout expiry permits login and resets `failed_login_attempts` | `src/modules/auth/auth.service.ts#L28-L54`, `tests/auth/auth.service.test.ts#L64-L89` |
| `REQ-3`, `AC-2`, `EC-5` | Bad email, empty password, >128B password -> 400 `INVALID_INPUT` | `src/modules/auth/login.schema.ts#L15-L21`, `tests/auth/login.schema.test.ts#L10-L38` |
| `REQ-4`, `AC-3`, `EC-1` | Unknown email executes dummy Argon2id hash; identical 401 payload | `src/modules/auth/password.ts#L6-L18`, `tests/auth/auth.service.test.ts#L18-L41` |
| `REQ-5`, `AC-4`, `EC-2` | Atomic SQL increment locks on 5th failure; 6th returns 429 + `Retry-After` | `src/modules/auth/session.repo.ts#L19-L44`, `tests/auth/session.repo.test.ts#L31-L68` |
| `EC-3`, `EC-4` | Unverified & disabled accounts return 403 only after password check | `src/modules/auth/auth.service.ts#L42-L50`, `tests/auth/auth.service.test.ts#L91-L124` |
| `EC-6` | `Secure` cookie in production; `LoginPage` disables submit while pending | `src/modules/auth/login.route.ts#L33-L41`, `tests/web/LoginPage.test.tsx#L14-L39` |

---

## 4. Sign-Off

All gates passed on fresh execution with `0` critical/high findings. Feature **User Email/Password Login** is **`VERIFIED`**.
