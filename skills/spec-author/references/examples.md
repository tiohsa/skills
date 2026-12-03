# Reference Examples for `spec-author`

Use these examples as structural references when drafting specifications. Match the user's input language in actual output while keeping the 5-section template headings (`1. Goal` through `5. Constraints`).

---

## Example 1: Single-Endpoint Feature

**User Prompt:**
> Add `GET /api/v1/health` returning `{ "status": "ok", "version": "<app_version>" }` with HTTP 200. It must not require auth and must not query the database. If `APP_VERSION` is unset, return `"unknown"`.

**Output `SPEC.md`:**

```markdown
# SPEC: Public Health Check Endpoint

## 1. Goal
- Expose an unauthenticated `GET /api/v1/health` endpoint that reports application liveness and build version without touching the database.

## 2. Non-goals / Out-of-scope
- Checking database, cache, or downstream service connectivity (readiness probes are excluded).
- Modifying authentication middleware for any existing endpoints.
- Adding metrics, rate limiting, or UI status pages.

## 3. Acceptance Criteria
- [ ] **Happy Path:** Given `APP_VERSION` is set to `"1.4.0"`, when an unauthenticated client sends `GET /api/v1/health`, then the server responds with HTTP `200` and JSON body `{ "status": "ok", "version": "1.4.0" }`.
- [ ] **Boundary Case (Unset Version):** Given `APP_VERSION` is unset or empty, when an unauthenticated client sends `GET /api/v1/health`, then the server responds with HTTP `200` and JSON body `{ "status": "ok", "version": "unknown" }`.
- [ ] **Error Case (Unsupported Method):** Given a client sends `POST /api/v1/health`, when the router handles the request, then the server responds with HTTP `405` Method Not Allowed and does not execute the health handler.
- [ ] **Backward Compatibility:** Given the existing authenticated `/api/v1/*` route suite, when a client sends a request without valid credentials, then auth middleware still rejects the request and existing `/api/v1/*` auth tests pass.

## 4. Public Interface / Data Contract
- **Endpoint:** `GET /api/v1/health` (unauthenticated)
- **Response (`200 OK`, `application/json`):** `{ "status": "ok", "version": "<app_version>" }`
- **DB Schema:** None

## 5. Constraints
- **Security:** Endpoint must not expose environment secrets, stack traces, or internal hostnames; only `status` and `version` are returned.
- **Performance:** Handler performs zero database or network I/O.
```

---

## Example 2: Bug Fix with `[ASSUMPTION]` Tags

**User Prompt:**
> Users report that CSV export crashes with a 500 error when a record's `notes` field contains a newline or double quote, or when there are 0 matching rows. Please draft a spec right away with reasonable defaults.

**Output `SPEC.md`:**

```markdown
# SPEC: Fix CSV Export Escaping and Empty Result Handling

## 1. Goal
- Prevent HTTP 500 crashes during CSV export by escaping RFC 4180 special characters, neutralizing formula prefixes, and returning a header-only CSV when zero records match.

## 2. Non-goals / Out-of-scope
- Changing the CSV column order, column names, or filter query semantics.
- Adding streaming pagination, async background jobs, or Excel (`.xlsx`) export support.
- Refactoring unrelated reporting endpoints or UI download buttons.

## 3. Acceptance Criteria
- [ ] **Happy Path (Escaping):** Given a matching record whose `notes` field contains newlines (`\n`), commas, or double quotes (`"`), when the user requests the CSV export, then the server responds with HTTP `200` (`text/csv`) and RFC 4180-escaped cell values so the parsed cell matches the original string.
- [ ] **Boundary Case (Empty Dataset):** Given zero records match the export filter, when the user requests the CSV export, then the server responds with HTTP `200` (`text/csv`) containing only the UTF-8 header row `[ASSUMPTION: return header-only CSV with 200 rather than 204/404]`.
- [ ] **Error / Security Case (Formula Injection Guard):** Given a string field starts with `=`, `+`, `-`, or `@`, when exported to CSV, then the cell is prefixed with a single quote (`'`) before RFC 4180 quoting `[ASSUMPTION: neutralize with leading "'" rather than rejecting the export]`.
- [ ] **Backward Compatibility:** Given records whose fields do not start with `=`, `+`, `-`, or `@`, when exported, then output remains byte-identical to prior formatting (fields starting with those four characters are intentionally prefixed for CSV safety), and the existing export and authorization test suites pass.

## 4. Public Interface / Data Contract
- **API:** Existing CSV export endpoint retains its URL, query parameters, `Content-Type: text/csv; charset=utf-8`, and `Content-Disposition` header.
- **DB Schema:** None

## 5. Constraints
- **Security:** Preserve existing tenant/user authorization checks on exported records and neutralize CSV formula prefixes in user-supplied text fields.
- **Performance:** Stream rows sequentially without buffering the full serialized CSV output in memory.
```

---

## Converting Vague Requirements to Verifiable Acceptance Criteria (Bad vs. Good)

| Vague Requirement (Bad) | Why It Fails Review / Testing | Verifiable Acceptance Criterion (Good) |
| --- | --- | --- |
| "The search endpoint should be fast." | "Fast" is subjective; reviewers and tests cannot verify a pass/fail threshold. | - [ ] **Happy Path:** Given a 10,000-item test fixture, when 20 concurrent clients send `GET /api/v1/items?q=widget`, then the server returns at most 50 items per page and responds in <= 200 ms at p95. |
| "Make password reset secure." | Leaves enumeration protection, token lifetime, and single-use rules undefined. | - [ ] **Error / Boundary Case:** Given an unregistered email address, when `POST /api/v1/auth/reset-request` completes, then it returns HTTP `202` with the same response body as a registered email (separate ACs cover token expiration and single-use invalidation). |
| "Handle invalid uploads gracefully." | Does not specify size limits, allowed MIME types, or HTTP status codes. | - [ ] **Error / Boundary Case:** Given a file larger than 5 MB or a MIME type outside `image/png` and `image/jpeg`, when `POST /api/v1/avatars` processes the request, then it rejects the upload with HTTP `413` (size) or `415` (type) and `{ "error": "<code>" }` without writing to storage. |
| "Make the form intuitive and prevent bad data." | Mixes subjective UX ("intuitive") with unstated validation rules. | - [ ] **Error / Boundary Case:** Given the `email` input is empty or fails HTML5 `type="email"` validation on submit, when the user clicks "Save", then submission is blocked, an inline error is linked via `aria-describedby`, and focus moves to the invalid field. |
