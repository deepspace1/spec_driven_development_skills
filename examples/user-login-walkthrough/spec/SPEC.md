# Feature Spec: User Email/Password Login

- **Status:** `approved`
- **Owner:** Auth Team
- **Project Memory:** Inherits stack, commands, style, and boundaries from [AGENTS.md](../AGENTS.md).

---

## Goal

Allow registered users to sign in with their email and password to establish an authenticated browser session, while protecting accounts against brute-force attacks and credential enumeration.

---

## Clarifications

1. **Session transport?** -> HTTP-only signed cookie (`sid`, 7-day sliding TTL) rather than a browser-stored JWT, to prevent XSS token exfiltration.
2. **Brute-force threshold?** -> Lock the account for 15 minutes after 5 consecutive failed password attempts (counter resets on successful login or lockout expiry).
3. **Unverified email accounts?** -> Reject login with HTTP `403` (`EMAIL_UNVERIFIED`) after verifying credentials, rather than silently issuing a partial session.

---

## Functional Requirements (EARS)

- **REQ-1 (Ubiquitous):** The authentication API shall normalize submitted email addresses by trimming leading/trailing whitespace and lowercasing before lookup.
- **REQ-2 (Event-Driven):** WHEN a user submits valid credentials for an active, email-verified account, the system shall create a server-side session record, reset `failed_login_attempts` to `0`, set an `HttpOnly` signed `sid` cookie, and return HTTP `200` with `{ user: { id, email, name } }`.
- **REQ-3 (Unwanted Behavior):** IF a user submits malformed input (missing/invalid email or empty password) THEN the system shall reject the request with HTTP `400` (`INVALID_INPUT`) before querying the database.
- **REQ-4 (Unwanted Behavior):** IF the email does not exist or the password does not match THEN the system shall return HTTP `401` (`INVALID_CREDENTIALS`) with an identical error message and constant-time password check delay.
- **REQ-5 (State-Driven / Unwanted):** WHILE an account's `locked_until` timestamp is in the future, IF a login attempt is made THEN the system shall reject it with HTTP `429` (`ACCOUNT_LOCKED`) and a `Retry-After` header in seconds without verifying the password.

---

## Acceptance Criteria

- **AC-1 (`REQ-1`, `REQ-2`):** Submitting `"  Alice@Example.com "` with the valid password returns HTTP `200`, creates a row in `sessions`, resets `failed_login_attempts` to `0`, and sets `Set-Cookie: sid=...; HttpOnly; SameSite=Lax; Path=/`.
- **AC-2 (`REQ-3`):** Submitting an empty password, missing `email`, or invalid email format returns HTTP `400` with `{ error: { code: "INVALID_INPUT", message: "..." } }`.
- **AC-3 (`REQ-4`):** Submitting an unknown email or wrong password returns the exact same HTTP `401` payload (`{ error: { code: "INVALID_CREDENTIALS", message: "Invalid email or password" } }`).
- **AC-4 (`REQ-5`):** On the 5th consecutive wrong password, `locked_until` is set to `now + 15 minutes`; the 5th failure returns `401`, and the 6th attempt within 15 minutes returns HTTP `429` with `Retry-After` > `0`.
- **AC-5 (`REQ-2`):** After `locked_until` expires, a valid password succeeds with HTTP `200` and resets `failed_login_attempts` to `0`.

---

## Edge Cases & Security Boundaries

- **EC-1 (Timing / Enumeration Defense):** Unknown-email requests must still execute an Argon2id dummy verification against a precomputed hash so response latency matches wrong-password requests.
- **EC-2 (Concurrent Brute-Force / TOCTOU):** Failed attempt increments must use an atomic SQL `UPDATE ... RETURNING` so parallel requests cannot bypass the 5-attempt lockout threshold.
- **EC-3 (Unverified Email):** Valid credentials on an account with `email_verified_at IS NULL` must return HTTP `403` (`EMAIL_UNVERIFIED`) without creating a session, and only *after* password verification succeeds (preserving anti-enumeration for wrong passwords).
- **EC-4 (Disabled Account):** Valid credentials on an account with `disabled_at IS NOT NULL` must return HTTP `403` (`ACCOUNT_DISABLED`) without creating a session.
- **EC-5 (Oversized Payload / Control Characters):** Passwords longer than 128 bytes or emails longer than 254 characters must be rejected with HTTP `400` (`INVALID_INPUT`) before Argon2id hashing (DoS protection).
- **EC-6 (Production Cookie Security & Double Submit):** In `NODE_ENV=production`, the `sid` cookie must include the `Secure` flag; in the UI, the submit button must disable while a login request is in flight to prevent duplicate submissions.

---

## Out of Scope (Deferred to V2)

- OAuth / Social Login (Google, GitHub) — candidate for a future `evolve-spec` delta.
- Multi-Factor Authentication (TOTP / WebAuthn).
- Password reset / forgot-password email flow (separate `SPEC-password-reset.md`).
- "Remember me" extended 30-day session toggle.
