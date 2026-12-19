# E2E Test Anti-Patterns (All Targets)

## Table of Contents
1. [Fixed Sleeps (`waitForTimeout` / `sleep`)](#1-fixed-sleeps-waitfortimeout--sleep)
2. [Shared Mutable State & Order Dependency](#2-shared-mutable-state--order-dependency)
3. [Brittle Browser Selectors & Duplicated Raw Locators](#3-brittle-browser-selectors--duplicated-raw-locators)
4. [Registering `waitForResponse` After Action](#4-registering-waitforresponse-after-action)
5. [Hollow Assertions & Masking Defects](#5-hollow-assertions--masking-defects)
6. [Monolithic Multi-Scenario Specs & Over-Testing in E2E](#6-monolithic-multi-scenario-specs--over-testing-in-e2e)
7. [AI-Specific E2E Anti-Patterns](#7-ai-specific-e2e-anti-patterns)
8. [Mocking Internal Services in E2E](#8-mocking-internal-services-in-e2e)
9. [CLI Subprocess & Environment Anti-Patterns](#9-cli-subprocess--environment-anti-patterns)
10. [Library / SDK E2E Anti-Patterns](#10-library--sdk-e2e-anti-patterns)
11. [Async & AI Agent E2E Anti-Patterns](#11-async--ai-agent-e2e-anti-patterns)

---

## 1. Fixed Sleeps (`waitForTimeout` / `sleep`)

**Incorrect:**
```typescript
await apiClient.post('/api/v1/jobs', { data: { type: 'export' } });
await new Promise((r) => setTimeout(r, 5000));
const res = await apiClient.get('/api/v1/jobs/latest');
expect((await res.json()).status).toBe('completed');
```

**Correct:**
```typescript
const created = await (await apiClient.post('/api/v1/jobs', { data: { type: 'export' } })).json();
const job = await pollUntil(
  async () => (await fetchJobById(apiClient, created.id)).json(),
  (j) => j.status === 'completed',
  { timeoutMs: 10_000, label: `job ${created.id} completion` },
);
expect(job.outputUrl).toMatch(/^https:\/\//);
```

## 2. Shared Mutable State & Order Dependency

- **Incorrect:** Test 1 creates `user@example.com` and Test 2 assumes `user@example.com` already exists, parallel tests reuse the same static JSON fixture record, or CLI tests write to shared repository directories or read the host `$HOME` / global config.
- **Correct:** Each test/worker seeds its own uniquely identified fixture (or isolated `mkdtemp` directory with sanitized `env`) and cleans up independently.

## 3. Brittle Browser Selectors & Duplicated Raw Locators

- **Incorrect:** `page.locator('//div[@class="card"]/button[1]')` or CSS class selectors like `.btn-primary` copied raw across specs.
- **Correct:** Search and reuse existing Page Objects; encapsulate semantic locators (`getByRole`, `getByLabel`, `data-testid`) inside Page Objects and add new POMs only for new screens.

## 4. Registering `waitForResponse` After Action

Registering a response waiter after clicking creates a race condition where the response arrives first and the waiter times out.

**Incorrect:**
```typescript
await page.getByRole('button', { name: 'Save' }).click();
const response = await page.waitForResponse((res) => res.url().endsWith('/api/v1/orders'));
expect(response.status()).toBe(201);
```

**Correct:**
```typescript
const responsePromise = page.waitForResponse(
  (res) => res.url().endsWith('/api/v1/orders') && res.request().method() === 'POST',
);
await page.getByRole('button', { name: 'Save' }).click();
const response = await responsePromise;
expect(response.status()).toBe(201);
```

## 5. Hollow Assertions & Masking Defects

- **Incorrect:** `expect(res).toBeDefined()`, bare `expect(() => parse('')).toThrow()`, asserting only HTTP `200`/`201` without verifying body fields or GraphQL `payload.errors`, asserting only `exitCode === 0` without checking `stdout`/`stderr` or file/DB side effects (or ignoring partial/corrupt files on CLI error paths), skipping a follow-up `GET` after `POST` or after a rejected `401`/`403` (missing persistence / non-destructive verification), relaxing `expect(res.status()).toBe(201)` to `expect(res.status()).toBeLessThan(500)`, or adding `test.skip()` to hide a failing test.
- **Correct:** Assert concrete visible text, status codes, headers, domain fields, GraphQL `errors`, format patterns (e.g., UUID regex), error classes/codes, or exit codes plus `stdout`/`stderr` and file/DB side effects; confirm persistence and unchanged state on rejections via subsequent `GET` (and absence of partial outputs on CLI failures); report application defects honestly instead of weakening or skipping expectations.

## 6. Monolithic Multi-Scenario Specs & Over-Testing in E2E

Keep each test focused on **one behavior (one aspect / user scenario)**. Multiple assertions checking different facets of that same scenario (e.g., HTTP status + persisted state, or UI banner + GraphQL response) are encouraged; unrelated lifecycles belong in separate tests. Push exhaustive validation permutations and fine-grained edge cases down to unit/component tests.

## 7. AI-Specific E2E Anti-Patterns

- **Patching test code to hide environment/data failures:** Do not work around uninitialized databases, stopped servers, or missing seeds by altering test logic or adding fallbacks. Classify these as **Environment / Data Issue**, stop, and report the missing prerequisite.
- **Relying on ad-hoc prompt instructions alone:** Conventions given only in chat drop out across context compaction and session switches. Enforce repository POM, locator, and assertion rules persistently through skills, `AGENTS.md` / `agents/rules/`, and static checks (`ast-grep` / ESLint / pre-write hooks).

## 8. Mocking Internal Services in E2E

- **Incorrect:** Mocking internal services, controllers, or repository layers inside E2E tests. This hides routing, middleware, SQL, and transaction integration bugs.
- **Correct:** Exercise the real stack end-to-end through public endpoints and stub only uncontrollable external third-party boundaries (payment, email, SMS, partner APIs).

## 9. CLI Subprocess & Environment Anti-Patterns

- **Calling internal CLI handlers directly:** Invoking command handler functions in-process misses argument parsing, exit codes, `stdout`/`stderr` separation, and packaging. Always spawn the compiled/runnable CLI entrypoint as a subprocess.
- **Shell-interpolated `exec(...)` without `timeout` or deterministic `env`:** Passing interpolated shell strings or inheriting host `HOME`, locale, timezone, and ANSI color output causes quoting bugs, hung interactive prompts, ANSI-escape flakiness, and host-config pollution. Use argument arrays (`execFile` / `spawn`) with explicit `timeout`, `NO_COLOR=1`, `TZ=UTC`, and an isolated `HOME`/`XDG_CONFIG_HOME`/`cwd`.
- **Brittle exact full-string `stdout` matching:** Asserting entire output strings containing timestamps, ANSI escape codes, or OS-specific absolute paths breaks on minor copy changes or CI formatting. Parse `--json` output, assert required tokens/regexes, and set `NO_COLOR=1`.
- **Current-clock or local-timezone-dependent batch assertions:** Assertions tied to today's date or local timezone fail across midnight, month-end, or UTC CI runners. Pin `TZ=UTC` and explicit reference-date flags (e.g., `--date`).
- **Falling back to internal calls or mocks when the binary is unbuilt:** Do not downgrade a CLI E2E test to an in-process unit call when the binary or runtime is missing. Classify as **Environment / Data Issue**, stop, and report the required build/setup command.

## 10. Library / SDK E2E Anti-Patterns

- **Importing `src/internal/*` or relying on repo-root `node_modules`:** Bypasses `exports`/`files` packaging, type definitions, and dependency checks (missing runtime deps hidden in `devDependencies`). Always test through the public entrypoint and packed consumer artifact.
- **Mocking internal `fetch` / HTTP wrappers with `toHaveBeenCalledWith`:** Skips real header construction, query encoding, error mapping, and retry logic. Use a local mock HTTP server at the wire boundary instead.
- **Long fixed `sleep` for retry/timeout tests:** Slows suites and flakes under CI load. Inject short backoff/timeout options into the SDK and assert request counts/elapsed behavior deterministically.
- **Shared SDK singletons, live sandboxes in PRs, or rewriting public contracts:** Reusing global client state leaks auth/caches across tests; hitting live sandboxes in PR checks breaks determinism; rewriting expected public error classes or return contracts on failure ships silent breaking changes.

## 11. Async & AI Agent E2E Anti-Patterns

- **Reading shared queues or webhook sinks without a per-test `correlationId`:** Parallel tests pick up each other's events and fail nondeterministically. Isolate with unique `correlationId` / `traceId` values or dedicated test topics.
- **Exact natural-language matching or ignoring tool traces and side effects:** Exact LLM string assertions break on harmless phrasing variance, while checking only final text lets hallucinated "completed" claims pass. Verify tool execution traces, structured schemas, and real DB/API side effects.
- **Live-LLM-only PR CI or single-turn-only coverage:** Running every test against live LLMs is slow, costly, and flaky; single-turn happy paths miss multi-turn context drift and adversarial failures. Use the 3-tier pyramid (unit -> mocked/recorded integration -> slim live E2E) plus multi-turn and OWASP LLM Top 10 suites.
- **Real accounts/host execution or raising retries to hide probabilistic failures:** Never run autonomous agents on production accounts or unisolated hosts; never mask quality drift by inflating retry counts instead of separating deterministic PR gates from pass-rate eval thresholds.
