# EARS Rubric & 5-Pillar Edge-Case Checklist

Run both checks during Phase 1 (`specify-feature`) before requesting spec approval.

---

## Part 1: EARS Syntax & "Unit Tests for English" Rubric

Every `REQ-*` MUST use one of the 5 **EARS (Easy Approach to Requirements Syntax)** patterns so requirements are unambiguous and directly testable:

| EARS Pattern | Syntax | Good Example |
|---|---|---|
| **Ubiquitous** | `The <system> shall <response>.` | `The AuthService shall hash passwords with Argon2id (m=65536, t=3) before persistence.` |
| **Event-driven** | `WHEN <trigger>, the <system> shall <response>.` | `WHEN a user submits POST /api/login with valid credentials, the AuthService shall issue an HttpOnly session cookie and return HTTP 200.` |
| **State-driven** | `WHILE <state>, the <system> shall <response>.` | `WHILE a user account is locked, the AuthService shall reject login attempts with HTTP 429 and a Retry-After header.` |
| **Optional feature** | `WHERE <feature enabled>, the <system> shall <response>.` | `WHERE MFA is enabled for the user, the AuthService shall require a valid 6-digit TOTP code before issuing a full session.` |
| **Unwanted behavior** | `IF <unwanted condition>, THEN the <system> shall <mitigation>.` | `IF the database connection times out (>3s), THEN the AuthService shall log a structured error with correlation_id and return HTTP 503 without stack traces.` |

### Banned Vague Adjectives (Replace Before Approval)

| Vague Word | Replace With Measurable Target |
|---|---|
| *"fast" / "responsive"* | Exact latency/throughput (`p95 < 200ms`, `LCP < 2.5s on 4G`) |
| *"secure" / "safe"* | Specific mechanism (`Argon2id`, `HttpOnly; Secure; SameSite=Lax`, `401`/`403` AuthZ check) |
| *"scalable" / "high volume"* | Concrete load target (`100 req/s sustained`, `10,000 rows paginated at max 100/page`) |
| *"robust" / "resilient"* | Explicit failure policy (`3 retries w/ exponential backoff + DLQ`, `circuit opens after 5 failures`) |
| *"intuitive" / "user-friendly"* | Exact UX state & feedback (`inline field error on blur`, `disabled submit button while pending`) |

---

## Part 2: 5-Pillar Edge-Case Checklist (`EC-*`)

Walk all 5 pillars for every feature spec. Only omit a pillar if genuinely inapplicable (note *N/A — reason* in review).

### 1. Data Validation & Boundaries
- `null`, `undefined`, empty string `""`, whitespace-only `"   "`, missing required fields
- Numeric boundaries: `0`, negative numbers, `MAX_INT` overflow, floating-point vs. integer cents/decimal precision for currency
- Schema strictness: strip unknown keys (prevent mass assignment), max string length, max array items, max JSON nesting depth
- Encoding & format: Unicode/emoji/RTL text, case/whitespace normalization (e.g., email trimming & lowercasing), malformed dates/timezones (enforce UTC)

### 2. Security & Least Privilege
- **AuthN & AuthZ order:** Authenticate and verify resource ownership / RBAC / tenant RLS *before* running business logic or returning data (prevent IDOR)
- **Injection & traversal:** Parameterized DB queries only; allow-listed URLs/hosts (anti-SSRF); canonicalized paths (anti-path-traversal); output encoding (anti-XSS)
- **Abuse & leakage:** Generic `401` errors (no user enumeration); rate limiting on auth/expensive endpoints; no secrets/tokens/PII in error responses or logs; verify real package names (anti-slopsquatting)

### 3. Concurrency & State
- **TOCTOU races:** Check-then-act sequences (balance debit, quota check, unique claim) wrapped in atomic DB transactions or conditional updates
- **Optimistic/pessimistic locking:** Version column / `SELECT ... FOR UPDATE` on concurrent edits; consistent lock ordering to avoid deadlocks
- **UI & client races:** Double-submit / rapid-click deduplication; stale async response cancellation; connection pool exhaustion and backpressure

### 4. Idempotency & Failure Modes
- **Idempotent mutations:** `Idempotency-Key` header or natural unique key on payment, order, and webhook handlers
- **Downstream failures:** Explicit timeouts on every external call; circuit breaker or graceful fallback when non-critical dependency is down
- **Partial failures & queues:** Atomic transaction rollback or compensating actions; bounded retries with jitter and Dead Letter Queue (DLQ)

### 5. Observability
- Structured logs with `correlation_id` / `request_id`, event name, and outcome
- Sensitive fields (`password`, `token`, `authorization`, `cookie`, PII) explicitly redacted
- Latency, error-rate, and saturation metrics/counters defined for critical paths
