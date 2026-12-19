# E2E Test Anti-Patterns (All Targets)

## Table of Contents
1. [Fixed Sleeps (`waitForTimeout` / `sleep`)](#1-fixed-sleeps-waitfortimeout--sleep)
2. [Shared Mutable State & Order Dependency](#2-shared-mutable-state--order-dependency)
3. [Brittle Browser Selectors & Duplicated Raw Locators](#3-brittle-browser-selectors--duplicated-raw-locators)
4. [Hollow Assertions & Masking Defects](#4-hollow-assertions--masking-defects)
5. [Monolithic Multi-Scenario Specs](#5-monolithic-multi-scenario-specs)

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

- **Incorrect:** Test 1 creates `user@example.com` and Test 2 assumes `user@example.com` already exists.
- **Correct:** Each test seeds its own uniquely identified fixture (or isolated workspace/temp dir) and cleans up independently.

## 3. Brittle Browser Selectors & Duplicated Raw Locators

- **Incorrect:** `page.locator('//div[@class="card"]/button[1]')` repeated across specs.
- **Correct:** Encapsulate semantic locators (`getByRole`, `getByLabel`, `data-testid`) inside Page Objects and reuse them across specs.

## 4. Hollow Assertions & Masking Defects

- **Incorrect:** `expect(res).toBeDefined()` or relaxing `expect(res.status()).toBe(201)` to `expect(res.status()).toBeLessThan(500)` after a failure.
- **Correct:** Assert concrete status codes, domain fields, error codes, or exit codes; report application defects instead of weakening expectations.

## 5. Monolithic Multi-Scenario Specs

Keep each test focused on **one behavior (one aspect / user scenario)**. Multiple assertions checking different facets of that same scenario (e.g., HTTP status + persisted state, or UI banner + GraphQL response) are encouraged; unrelated lifecycles belong in separate tests.
