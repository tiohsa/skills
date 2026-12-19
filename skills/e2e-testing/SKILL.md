---
name: e2e-testing
description: Use when implementing, updating, or fixing E2E tests (browser, API, CLI, SDK, async) from specs. Do not use for unit tests or runner setup.
metadata:
  author: "custom"
  tags:
    - e2e
    - testing
    - playwright
    - api-testing
    - verification
---

# Multi-Target E2E Testing

## Purpose

Guide reliable, maintainable end-to-end (E2E) test implementation across browser UI, HTTP/GraphQL/RPC APIs, CLI/batch jobs, libraries/SDKs, and async/event-driven workflows from frozen specifications while enforcing repository guardrails, test data isolation, and honest failure diagnosis. Write explanations and test lists in the same language as the user's input.

## Prerequisites

- An existing E2E test runner or harness configured in the repository (e.g., Playwright, Supertest, `pytest` + `httpx`, CLI test runner) and a reachable target environment.
- A frozen `SPEC.md`, issue Acceptance Criteria, or user-flow scenario describing expected end-to-end behavior.
- Optional: `playwright-cli` (or browser inspection tooling) when observing live browser UI flows.

## Instructions

### Guardrails

- **Repository Precedence**: Always inspect and obey `AGENTS.md`, `e2e/AGENTS.md`, `agents/rules/testing-anti-patterns.md`, and repository-local E2E docs/tips (when present) before applying generic defaults.
- **No Silent Environment Changes**: Never run package, driver, or browser installation commands (e.g., `npm install`, browser binary installers, `pip install`) without explicit user approval.
- **Scope & Destructive-Action Boundary**: Restrict edits to E2E tests, test helpers/fixtures/Page Objects, and verification maps (do not modify production application code without explicit user approval). Require explicit user confirmation before destructive operations (e.g., deleting existing tests, resetting shared databases, or mutating shared staging environments).
- **No Test Tampering**: Never weaken assertions, skip tests, or rewrite expected behavior to make a failing E2E test pass when the application has a defect. Classify failures honestly first.
- **Data Isolation & Secret Hygiene**: Isolate test data per test/worker and clean up side effects. Never hardcode credentials, API keys, or PII; use existing auth fixtures or environment variables and redact exposed values with `<REDACTED>`.
- **Bounded Retries**: Limit diagnose-and-fix loops to at most **3 attempts** per failing test before stopping and reporting root-cause findings to the user.

### Target Routing & Auxiliary References (Read On Demand)

Select the matching reference file(s) based on the E2E target before writing code:

- **Browser / Web UI E2E** (Playwright, POM, locators, UI + network verification, `playwright-cli` observation): Read [references/browser-playwright.md](references/browser-playwright.md)
- **API E2E** (REST, GraphQL, gRPC, auth/RBAC, multi-step lifecycle, idempotency, schema contracts): Read [references/api-e2e-patterns.md](references/api-e2e-patterns.md)
- **CLI & Batch E2E** (subprocess execution, Tripartite Contract: exit codes, stdout/stderr, file/DB side effects, workspace/env isolation, batch idempotency): Read [references/cli-batch-patterns.md](references/cli-batch-patterns.md)
- **Async, Event-Driven & AI Agent E2E** (bounded polling, correlation IDs, DLQ/idempotency, 3-tier agent pyramid, tool traces, deterministic vs. eval suites, sandboxing): Read [references/async-agent-patterns.md](references/async-agent-patterns.md)
- **Library / SDK E2E** (public entrypoints, pack & install consumer smoke, wire-level mock servers, retry/timeout/cancel, ESM/CJS & types): Read [references/library-sdk-patterns.md](references/library-sdk-patterns.md)
- **Anti-Patterns & Refactoring** (fixed sleeps, brittle selectors, state pollution, hollow assertions, monolithic specs): Read [references/e2e-anti-patterns.md](references/e2e-anti-patterns.md)

### Workflow

#### Step 1: Discover Guardrails, Target Type & Commands
1. Inspect `AGENTS.md`, `e2e/AGENTS.md`, `agents/rules/testing-anti-patterns.md`, repository E2E docs/tips (when present), project manifests (`package.json`, `pyproject.toml`, `Makefile`), and existing E2E helpers/fixtures/Page Objects.
2. Classify the E2E target(s) required by the spec: **Browser**, **API**, **CLI/Batch**, **Library/SDK**, or **Async/Event-Driven/AI Agent**, and load only the corresponding reference file(s).
3. Identify both:
   - **Fast targeted E2E command** (single spec file or filtered suite) for iterative verification.
   - **Full verification gate** (e.g., `node verification/verify-cli.mjs` or the single verification command in `AGENTS.md`).

#### Step 2: Scope E2E Test List (Avoid Unit-Test Duplication)
1. From the frozen `SPEC.md`, Acceptance Criteria, or flow description, extract only **E2E-worthy end-to-end flows**: critical happy paths, auth/permission boundaries, key validation/error contracts, persistence/side-effect transitions, and cross-component contracts. Keep pure-logic permutations in unit tests (`test-driven-development`).
2. **Browser vs. API E2E routing:** Route API error contracts, auth/RBAC/cross-tenant matrices, and idempotency/conflict checks to **API E2E** rather than Browser E2E, and reuse API clients/fixtures for Browser E2E test data seeding and auth shortcuts.
3. **Library / SDK E2E checklist:** For **Library/SDK** targets, include standard SDK contract scenarios: auth headers, public error classes, `5xx`/`429` retries, timeout/`AbortSignal` cancellation, pagination/streaming, and consumer pack/type smoke checks.
4. **Async / AI Agent routing & anti-hallucination:** Separate deterministic PR-gate E2E tests (async state convergence, mocked/recorded LLM tool trajectories) from probabilistic real-LLM eval and adversarial suites via tags/directories. For AI agents, verify **(1) expected tool trace, (2) real DB/API side effect, and (3) refusal of forbidden/injected actions** — never pass on `toBeDefined()` or natural-language text alone.
5. Keep each test scoped to **one behavior (one aspect / user scenario)** — multiple assertions are allowed when verifying different facets (e.g., UI + API payload, or HTTP status + DB/subsequent GET state) of that same behavior.
6. For non-trivial changes, present the concise E2E test list (grouped by target type) in chat before writing code.

#### Step 3: Reuse Existing Helpers, Fixtures & Page Objects
1. Search existing Page Objects, API clients, CLI runners, auth fixtures, and test data factories before creating new abstractions.
2. For **Browser E2E**, when live locators or navigation steps are uncertain and `playwright-cli` is available, observe the real page via `playwright-cli` rather than guessing selectors, while keeping all generated code compliant with repository POM and guardrail rules.
3. Isolate state per test (unique IDs, API seeding/cleanup, or isolated workspaces/temp dirs) so tests remain independent and parallel-safe.

#### Step 4: Implement E2E Tests
1. Implement one scenario at a time using clear AAA / Given-When-Then structure.
2. Enforce concrete, deterministic assertions: exact status codes, domain payloads, error classes/codes, exit codes, or accessible UI states (ban hollow assertions like `toBeDefined()`).
3. Ban fixed sleeps (`waitForTimeout`, `sleep`) in favor of web-first auto-waiting, explicit network waits, or bounded polling helpers.

#### Step 5: Execute, Diagnose & Classify Failures
1. Run the fast targeted E2E command.
2. **Fallback if execution is unavailable:** If the target server, database, browser binary, or runner cannot execute in the current environment, stop before claiming pass/fail. Report the exact command and missing prerequisite to the user without auto-installing anything.
3. **Honest Failure Diagnosis (Max 3 Attempts):** When a test fails, inspect logs/traces/responses and classify the cause before editing:
   - **Application Defect:** Report the failure with reproduction steps and log/trace evidence; do not alter assertions to mask the bug.
   - **Spec / Contract Change:** Confirm intended behavior with the user before updating expectations.
   - **Test Implementation Defect (selector, timing, fixture, isolation):** Fix the test/helper and re-run.
   - **Environment / Data Issue (uninitialized DB, unreachable server, missing seed/credentials, external outage):** Stop and report the missing prerequisite or environment failure instead of editing test code to work around it.

#### Step 6: Update Verification Map & Run Final Gate
1. If `verification/feature-map.json` exists, update the feature-to-E2E mapping per repository conventions.
2. Run static checks, linters, type checks, and the repository's full verification command (e.g., `node verification/verify-cli.mjs` or the command in `AGENTS.md`) to confirm green status.
3. If the same E2E failure pattern repeats 3 or more times across tasks, recommend promoting a static lint or `ast-grep` rule (Three-Strike Rule).

### Output Format

Summarize completed E2E work concisely:

```markdown
### E2E Implementation Summary
- **Target Type(s):** <Browser | API | CLI | SDK | Async>
- **Covered Scenarios:** <bulleted list mapping SPEC/AC -> spec file>
- **Helpers / Fixtures / Page Objects Updated:** <file paths or "Reused existing">
- **Targeted E2E Run:** <exact command and PASS / NOT RUN status>
- **Final Verification Gate:** <exact command and PASS / NOT RUN status>
- **Failure Diagnosis / Notes:** <none, or defect/assumption details>
```

## Examples

**Input:**
> Implement E2E tests for the frozen `SPEC.md` of `POST /api/v1/orders` (API lifecycle: create -> fetch -> reject unauthorized cancellation) and the checkout confirmation UI (Browser).

**Output (Excerpt):**
```markdown
### Proposed E2E Test List
- **API E2E (`e2e/api/orders.spec.ts`)**
  1. **Happy Path:** Authenticated member creates an order (`201`), then `GET /api/v1/orders/:id` returns persisted `status: "pending"` and matching totals.
  2. **Authorization Boundary:** Another non-admin user attempting `POST /api/v1/orders/:id/cancel` receives `403` with `error: "forbidden"` and order state remains `"pending"`.
- **Browser E2E (`e2e/browser/checkout.spec.ts`)**
  3. **Happy Path:** Authenticated member submits checkout via `CheckoutPage` POM -> displays confirmation banner and `POST /api/v1/orders` returns `201`.
```

## Limitations

- Guide-only skill: does not install browser binaries, provision databases/staging servers, or configure E2E frameworks from scratch.
- Fine-grained pure-logic permutations belong in unit tests (`test-driven-development`), not E2E suites.
- Cannot confirm live E2E execution in sandboxed environments lacking a running target service or browser binary.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Flaky timing failures in CI | Fixed `waitForTimeout()` / `sleep` or missing readiness wait | Replace sleeps with web-first assertions, `waitForResponse`, or bounded condition polling |
| Tests pass individually but fail in parallel | Shared mutable DB rows, static emails, or shared temp files | Generate unique per-test IDs/workspaces and clean up via API/fixtures |
| Selector breaks after minor UI change | CSS class, DOM hierarchy, or XPath used | Move locator into Page Object using `getByRole`, `getByLabel`, or `data-testid` |
| Runner, server, or browser missing | Environment lacks running target or installed binary | Do not auto-install; stop, report exact command and missing prerequisite, and ask user |
| Agent weakens assertions after failure | Self-grading bias masking a real defect | Stop and classify failure (app defect vs. spec change vs. test defect vs. environment/data issue); report app defects and environment gaps honestly |
