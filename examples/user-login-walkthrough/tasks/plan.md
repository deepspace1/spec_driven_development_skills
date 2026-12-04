# Technical Plan: User Email/Password Login

- **Status:** `approved`
- **Spec:** [spec/SPEC.md](../spec/SPEC.md)
- **Tasks:** [tasks/todo.md](./todo.md)

---

## 1. Component & Dependency Graph

```text
  [LoginPage.tsx]
         │  POST /api/v1/auth/login
         ▼
  [login.route.ts] ──▶ [login.schema.ts] (Zod validation -> 400 INVALID_INPUT)
         │
         ▼
  [auth.service.ts] ──▶ [password.ts] (Argon2id verify + dummy hash)
         │
         ├──▶ [user.repo.ts] / SQL (lookup + atomic failed_login_attempts / locked_until)
         └──▶ [session.repo.ts] (insert sessions row, 7-day TTL)
```

---

## 2. Contracts

### HTTP Endpoint: `POST /api/v1/auth/login`

- **Request JSON:**
  ```json
  { "email": "alice@example.com", "password": "correct-horse-battery" }
  ```
- **Responses:**
  - `200 OK` + `Set-Cookie: sid=<signed-token>; Path=/; HttpOnly; SameSite=Lax[; Secure]`:
    ```json
    { "user": { "id": "usr_01J...", "email": "alice@example.com", "name": "Alice" } }
    ```
  - `400 Bad Request` (`INVALID_INPUT`): invalid email, empty password, email > 254 chars, or password > 128 bytes.
  - `401 Unauthorized` (`INVALID_CREDENTIALS`): `{ "error": { "code": "INVALID_CREDENTIALS", "message": "Invalid email or password" } }`.
  - `403 Forbidden` (`EMAIL_UNVERIFIED` or `ACCOUNT_DISABLED`): returned only when password matches.
  - `429 Too Many Requests` (`ACCOUNT_LOCKED`) + `Retry-After: <seconds>`: returned when `locked_until > NOW()`.

### Database Contract (`src/db/migrations/004_auth_sessions.sql`)

- Alter `users`: add `failed_login_attempts INTEGER NOT NULL DEFAULT 0`, `locked_until TIMESTAMPTZ NULL`, `email_verified_at TIMESTAMPTZ NULL`, `disabled_at TIMESTAMPTZ NULL`.
- Create `sessions`: `(id UUID PRIMARY KEY, user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE, token_hash TEXT NOT NULL UNIQUE, expires_at TIMESTAMPTZ NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW())` with index on `(user_id)` and `(expires_at)`.

---

## 3. Risks & Mitigations

| Risk | Mitigation |
| :--- | :--- |
| **Account enumeration via timing** | `password.ts` exports `DUMMY_ARGON2_HASH` generated at startup; `auth.service.ts` runs `verifyPassword` even when `user === null`. |
| **Race condition on lockout counter (TOCTOU)** | `recordFailedAttempt(userId)` executes single atomic SQL `UPDATE users SET failed_login_attempts = CASE WHEN locked_until IS NOT NULL AND locked_until <= NOW() THEN 1 ELSE failed_login_attempts + 1 END, locked_until = CASE WHEN ... >= 5 THEN NOW() + INTERVAL '15 minutes' ELSE NULL END ... RETURNING ...`. |
| **Argon2 DoS on huge passwords** | `login.schema.ts` enforces `password.length >= 1 && Buffer.byteLength(password, 'utf8') <= 128` before hitting `auth.service.ts`. |

---

## 4. Test Traceability Matrix

| ID | Verification Target | Test File & Case | Task |
| :--- | :--- | :--- | :--- |
| `REQ-1`, `AC-1` | Trim + lowercase email; 200 + session + cookie | `tests/auth/login.route.test.ts` (`logs in with normalized email and sets HttpOnly cookie`) | `T004` |
| `REQ-2`, `AC-5` | Lockout expiry allows login & resets counter | `tests/auth/auth.service.test.ts` (`resets failed attempts after lockout expires`) | `T003` |
| `REQ-3`, `AC-2`, `EC-5` | Bad email, empty/oversized password -> 400 | `tests/auth/login.schema.test.ts` (`rejects invalid email and >128 byte password`) | `T002` |
| `REQ-4`, `AC-3`, `EC-1` | Unknown email vs wrong pass identical 401 + dummy verify | `tests/auth/auth.service.test.ts` (`runs dummy hash on unknown email and returns identical error`) | `T003` |
| `REQ-5`, `AC-4`, `EC-2` | 5 failures lock; 6th returns 429 + `Retry-After`; atomic under concurrency | `tests/auth/session.repo.test.ts` + `tests/auth/login.route.test.ts` (`locks after 5 parallel failures and returns 429`) | `T001`, `T004` |
| `EC-3`, `EC-4` | Unverified -> 403; disabled -> 403 (only if password valid) | `tests/auth/auth.service.test.ts` (`rejects unverified and disabled users only after password match`) | `T003` |
| `EC-6` | `Secure` cookie in prod; UI disables submit while pending | `tests/auth/login.route.test.ts` + `tests/web/LoginPage.test.tsx` (`disables submit button while request is in flight`) | `T004`, `T005` |
