# Library / SDK E2E Patterns

## Table of Contents
1. [Scope & Boundaries (Consumer Perspective)](#1-scope--boundaries-consumer-perspective)
2. [Public Entrypoint, Pack & Install & Type Contracts](#2-public-entrypoint-pack--install--type-contracts)
3. [Wire-Level Transport & Resilience Verification](#3-wire-level-transport--resilience-verification)
4. [Error Contracts, Resource Hygiene & Runtime Matrix](#4-error-contracts-resource-hygiene--runtime-matrix)
5. [Secret Hygiene & Instance Isolation](#5-secret-hygiene--instance-isolation)

---

## 1. Scope & Boundaries (Consumer Perspective)

Library and SDK E2E tests treat the built, packaged artifact (tarball, wheel, jar) as a black box installed by an external consumer, exercising only its **public surface** from initialization through wire communication, type resolution, and cleanup.

- **Control boundary:** Public entrypoint `import` / `require`, SDK initialization options (auth, base URL, timeout, retry), public method calls, and type definitions (`.d.ts` / type stubs).
- **Verification targets:** Return values/structured data, public custom error classes/codes, wire-level requests (headers, `User-Agent`, signatures, payloads), streams/pagination results, and resource cleanup (no leaked timers, sockets, or file handles).
- **Test in Library / SDK E2E:**
  - **Packaging & resolution (Consumer Smoke Test):** Install the packed artifact (`npm pack` / built wheel) into an isolated temp project and verify ESM/CJS imports, types, and runtime dependencies resolve without omissions.
  - **Chained user scenarios:** Client init -> auth -> multi-method lifecycle (`create -> get -> update`) -> close.
  - **Resilience & transport contracts:** Timeouts, `AbortSignal`/cancellation, exponential backoff retry (`5xx` / `429` + `Retry-After`), pagination, streaming, and custom transport overrides.
  - **Public error contracts & backward compatibility:** Documented custom error classes and properties for server errors and invalid inputs.
- **Delegate to unit tests:**
  - Internal parser or helper algorithm branches and exhaustive boundary matrices.
  - Non-public `internal/*` module call counts or private internal state.

---

## 2. Public Entrypoint, Pack & Install & Type Contracts

- **Import through the public entrypoint only:** Import the package name (or public `index.*` / `public/*`), never `src/internal/*`.
- **Run Pack & Install consumer tests:** Install the packed artifact into an isolated temporary project so missing `exports` / `files` entries or misplaced `devDependencies` (runtime `MODULE_NOT_FOUND`) are caught before release. Reuse existing repository pack/smoke commands (e.g., `npm run test:e2e:pack`) discovered in Step 1; never run ad-hoc network `npm install` / `pip install` without explicit user approval (`No Silent Environment Changes`).
- **Verify type-level contracts:** Run consumer-side type checks (`tsc --noEmit`, `mypy`, `pyright`) against the packaged type definitions.

**Incorrect (importing `src/internal/*` and mocking internal `fetch`):**
```typescript
import { httpRequest } from '../src/internal/http';
vi.mock('../src/internal/http');
await client.createOrder({ sku: 'A1' });
expect(httpRequest).toHaveBeenCalledWith('/orders', expect.anything());
```

**Correct (public entrypoint against a local mock HTTP server verifying wire contract and retry):**
```typescript
import { createServer } from 'node:http';
import { ApiClient, RateLimitError } from 'my-sdk';

test('retries once on 503 with auth header and returns parsed order', async () => {
  const seenAuth: Array<string | undefined> = [];
  let attempts = 0;
  const server = createServer((req, res) => {
    seenAuth.push(req.headers.authorization);
    attempts += 1;
    if (attempts === 1) {
      res.writeHead(503, { 'content-type': 'application/json' }).end('{"error":"unavailable"}');
      return;
    }
    res.writeHead(200, { 'content-type': 'application/json' }).end('{"id":"ord_1","status":"pending"}');
  });
  await new Promise<void>((resolve) => server.listen(0, '127.0.0.1', resolve));
  try {
    const { port } = server.address() as { port: number };
    const client = new ApiClient({
      baseUrl: `http://127.0.0.1:${port}`,
      apiKey: 'test-key-redacted',
      maxRetries: 2,
      retryDelayMs: 10,
    });
    const order = await client.getOrder('ord_1');
    expect(order).toEqual({ id: 'ord_1', status: 'pending' });
    expect(attempts).toBe(2);
    expect(seenAuth).toEqual(['Bearer test-key-redacted', 'Bearer test-key-redacted']);
  } finally {
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
});

test('surfaces RateLimitError without retrying 400-level client errors', async () => {
  // Configure local server to return 429 with Retry-After or 400 validation error
  const client = new ApiClient({
    baseUrl: mock429ServerUrl,
    apiKey: 'test-key-redacted',
    maxRetries: 0,
  });
  await expect(client.getOrder('bad')).rejects.toThrow(RateLimitError);
});
```

---

## 3. Wire-Level Transport & Resilience Verification

- **Verify at the wire boundary:** Use a local mock HTTP server (`http.createServer`, `MSW`, or `WireMock`) so real serialization, headers, auth tokens, query encoding, and response parsing execute end-to-end.
- **Test resilience deterministically:** Cover `503 -> 200` retry success, non-retryable `4xx` immediate failure, `429` + `Retry-After` handling, timeout exceedance (`TimeoutError`), and `AbortSignal` cancellation by injecting short backoff/timeout options (never long fixed sleeps).
- **Separate live sandbox tests:** Gate tests hitting real external sandboxes behind explicit tags/env vars so PR checks remain offline, fast, and deterministic.

---

## 4. Error Contracts, Resource Hygiene & Runtime Matrix

- **Assert concrete public error types:** Ban `toBeDefined()` and bare `toThrow()`. Assert specific exported error classes (e.g., `RateLimitError`), HTTP status, request ID, and error codes.
- **Check resource cleanup:** After failures or cancellations, confirm no leaked timers, open sockets, or file handles prevent clean process shutdown.
- **Verify module and runtime matrix:** For dual JS/TS packages, run the core smoke scenario under both ESM (`import`) and CJS (`require`). For Browser/Edge SDKs, verify no unintended Node-only APIs (`fs`, `Buffer`) leak into non-Node builds.

---

## 5. Secret Hygiene & Instance Isolation

- **Isolate and redact secrets:** Inject sandbox API keys solely via environment variables, and assert authorization headers/tokens are redacted from error objects, debug logs, and traces.
- **Fresh instances per test:** Construct a new SDK client and reset mock server handlers in each test so singleton caches, tokens, or retry counters never leak across parallel tests.
