# Bug Investigation Output Examples (Golden Examples)

These examples demonstrate the expected structure, tone, confirmation gate, probability calibration, and redaction rules defined in `SKILL.md`.

---

## Example 1: Pattern A (Root Cause Confirmed)

**User Input**:
"Calling the profile update endpoint (`PATCH /api/users/me`) with only `nickname` returns `500 Internal Server Error` with `TypeError: Cannot read properties of undefined (reading 'trim')`."

**Output**:

### 1. Investigation Summary
- **Conclusion**: Partial update requests to `PATCH /api/users/me` omit the optional `bio` field, and `updateUserProfile` calls `.trim()` on `input.bio` when `input.bio` is `undefined`.
- **Defective Location**: `src/features/user/user.service.ts:42` (`updateUserProfile`)

### 2. Root Cause Explanation
- **Mechanism**:
  1. The client sends `{ "nickname": "taro" }`, leaving `req.body.bio` as `undefined`.
  2. `src/features/user/user.controller.ts:28` validates the payload against a partial-update schema that permits `bio: undefined` and forwards it to `updateUserProfile`.
  3. `src/features/user/user.service.ts:42` unconditionally executes `const normalizedBio = input.bio.trim();`, throwing a `TypeError` that results in HTTP 500.
- **Evidence**:
  - The stack trace line matches `src/features/user/user.service.ts:42` 1-to-1.
  - `git log -n 3 src/features/user/user.service.ts` confirms that commit `a1b2c3d` recently added `.trim()` sanitization.
  - Existing unit tests always supplied both `nickname` and `bio`, masking the partial-update defect. No other fields or DB operations are involved, ruling out alternative causes.

### 3. Recommended Fix Direction (Reference Only)
- Guard the sanitization with `input.bio !== undefined` (or optional chaining `input.bio?.trim()`) and add a unit test covering partial updates where `bio` is omitted.

---

## Example 2: Pattern B (Root Cause Unconfirmed — Ranked Hypotheses)

**User Input**:
"In production, clicking Confirm Order occasionally times out during lunch hours. I do not have the error logs yet."

**Output**:

### 1. Investigation Summary
- **Status**: Root cause unconfirmed (narrowed to ranked hypotheses)
- **Inspected Scope**: `src/features/order/order.service.ts`, `src/lib/paymentClient.ts`, `prisma/schema.prisma`, `git log -n 10`
- **Constraints / Unverified Assumptions**: Production application logs, DB slow-query/pool metrics, and external payment API latency metrics are not available; load reproduction has not been run locally.

### 2. Candidate Causes & Probabilities

| Rank | Candidate Cause | Probability | Suspected Area (File / Layer) |
| :--- | :--- | :---: | :--- |
| 1 | DB connection pool exhaustion caused by synchronous external payment API calls inside a DB transaction | **50%** | `src/features/order/order.service.ts:74-118` |
| 2 | Peak-hour latency spikes in the external payment API combined with missing HTTP request timeout | **30%** | `src/lib/paymentClient.ts:19` |
| 3 | Row-level lock contention on the inventory table during concurrent orders for popular items | **10%** | `src/features/order/order.service.ts:82` |
| - | Other / Unidentified factors (out of inspected scope or missing info) | **10%** | `Production infra / LB or WAF timeout settings` |

### 3. Evidence & Mechanism per Candidate
- **Candidate 1: DB connection pool exhaustion via external API call inside transaction (Probability: 50%)**
  - **Hypothesized Mechanism**: `paymentClient.charge()` is awaited inside `prisma.$transaction`. During lunch-hour traffic spikes, slower payment responses hold DB connections open, causing subsequent requests to time out waiting for a pool connection.
  - **Supporting Evidence**: Confirmed in `src/features/order/order.service.ts:74-118` that external network I/O occurs inside an open DB transaction. Strongly matches peak-hour intermittent timeouts.
  - **Why Unconfirmed (Gaps / Counter-evidence)**: No production logs or DB metrics confirming pool saturation (e.g., Prisma `P2024` connection pool timeout).
- **Candidate 2: External payment API latency spike with no timeout configured (Probability: 30%)**
  - **Hypothesized Mechanism**: The `fetch` call at `src/lib/paymentClient.ts:19` lacks `AbortSignal.timeout`, so slow upstream responses block until the upstream HTTP/LB timeout fires.
  - **Supporting Evidence**: Verified missing timeout option at `src/lib/paymentClient.ts:19` (auth header uses `Authorization: Bearer <REDACTED>`).
  - **Why Unconfirmed (Gaps / Counter-evidence)**: Missing upstream response-time telemetry to confirm whether latency originates in the payment provider or internal DB.
- **Candidate 3: Inventory row-level lock contention (Probability: 10%)**
  - **Hypothesized Mechanism**: Concurrent orders for the same SKU queue behind `SELECT ... FOR UPDATE`, cascading into request timeouts.
  - **Supporting Evidence**: Exclusive row lock query confirmed at `src/features/order/order.service.ts:82`.
  - **Why Unconfirmed (Gaps / Counter-evidence)**: Unclear whether timeouts cluster around specific SKUs.

### 4. Next Actions to Confirm the Root Cause
1. **Inspect production error logs around timeout timestamps (Highest priority)**: Distinguish between DB pool timeout errors (Candidate 1), lock wait timeouts (Candidate 3), and LB/proxy `504 Gateway Timeout` without DB errors (Candidate 2 or infra).
2. **Check DB active connections and lock-wait metrics during lunch hours**: Directly separates Candidate 1 from Candidate 3.
3. **Check `paymentClient.charge()` latency logs or provider status**: Confirms or rules out Candidate 2.
