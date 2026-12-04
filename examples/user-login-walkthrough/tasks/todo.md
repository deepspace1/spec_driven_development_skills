# Tasks: User Email/Password Login

- **Status:** `completed` *(tasks begin as `- [ ]` before `implement-spec` and are checked `- [x]` only after their `Verify` command passes)*
- **Plan:** [tasks/plan.md](./plan.md)
- **Spec:** [spec/SPEC.md](../spec/SPEC.md)

---

- [x] **T001 [US1] Add auth sessions migration and atomic lockout repository (`src/db/migrations/004_auth_sessions.sql`, `src/modules/auth/session.repo.ts`)**
  - **Acceptance:** `REQ-2`, `REQ-5`, `AC-1`, `AC-4`, `EC-2` — Creates `sessions` table + `users` lockout columns; `recordFailedAttempt` atomically increments and sets 15-min `locked_until` on attempt 5; `resetAttemptsAndCreateSession` resets counter and inserts SHA-256 hashed session token.
  - **Files:** `src/db/migrations/004_auth_sessions.sql`, `src/modules/auth/session.repo.ts`, `tests/auth/session.repo.test.ts`
  - **Verify:** `npx vitest run tests/auth/session.repo.test.ts`

- [x] **T002 [P] [US1] Implement login input Zod schema and Argon2id password helper (`src/modules/auth/login.schema.ts`, `src/modules/auth/password.ts`)**
  - **Acceptance:** `REQ-1`, `REQ-3`, `AC-2`, `EC-1`, `EC-5` — Trims/lowercases email (max 254 chars), enforces non-empty password <= 128 UTF-8 bytes, and exposes `verifyPassword` + `DUMMY_ARGON2_HASH`.
  - **Files:** `src/modules/auth/login.schema.ts`, `src/modules/auth/password.ts`, `tests/auth/login.schema.test.ts`
  - **Verify:** `npx vitest run tests/auth/login.schema.test.ts`

- [x] **T003 [US1] Implement `AuthService.login` with enumeration defense and account state checks (`src/modules/auth/auth.service.ts`)**
  - **Acceptance:** `REQ-2`, `REQ-4`, `REQ-5`, `AC-3`, `AC-5`, `EC-1`, `EC-3`, `EC-4` — Checks active lockout before hashing; executes dummy hash when user is missing; checks `email_verified_at` and `disabled_at` only after valid password; returns `AppError` codes.
  - **Files:** `src/modules/auth/auth.service.ts`, `tests/auth/auth.service.test.ts`
  - **Verify:** `npx vitest run tests/auth/auth.service.test.ts`

- [x] **T004 [US1] Implement `POST /api/v1/auth/login` Fastify route and cookie flags (`src/modules/auth/login.route.ts`)**
  - **Acceptance:** `REQ-2`, `REQ-3`, `REQ-4`, `REQ-5`, `AC-1`..`AC-4`, `EC-6` — Validates request with `login.schema.ts`, sets `HttpOnly; SameSite=Lax` signed `sid` cookie (`Secure` in production), sets `Retry-After` on `429`.
  - **Files:** `src/modules/auth/login.route.ts`, `tests/auth/login.route.test.ts`
  - **Verify:** `npx vitest run tests/auth/login.route.test.ts`

- [x] **T005 [P] [US1] Build `LoginPage` form with double-submit lock and error states (`src/web/pages/LoginPage.tsx`)**
  - **Acceptance:** `AC-1`, `AC-3`, `AC-4`, `EC-3`, `EC-6` — Disables submit button while pending; displays accessible inline errors for `401`, `403`, and `429` (`Retry-After` countdown).
  - **Files:** `src/web/pages/LoginPage.tsx`, `tests/web/LoginPage.test.tsx`
  - **Verify:** `npx vitest run tests/web/LoginPage.test.tsx`
