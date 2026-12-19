# API E2E Patterns (REST / GraphQL / RPC)

## Table of Contents
1. [End-to-End API Scope](#1-end-to-end-api-scope)
2. [State Lifecycle Verification](#2-state-lifecycle-verification)
3. [Auth, RBAC & Error Contract Checks](#3-auth-rbac--error-contract-checks)
4. [Idempotency & Concurrency Checks](#4-idempotency--concurrency-checks)
5. [Test Data Isolation & Cleanup](#5-test-data-isolation--cleanup)

---

## 1. End-to-End API Scope

API E2E tests exercise the real HTTP/GraphQL/RPC stack (routing, auth middleware, validation, domain logic, database persistence, serialization) through public endpoints without mocking internal services.

Verify:
- HTTP status code and `Content-Type` / required headers.
- Concrete response schema/values (not just `toBeDefined()`).
- Real persistence or state transitions via subsequent read/write calls.

---

## 2. State Lifecycle Verification

Verify end-to-end persistence by chaining public API calls within one coherent behavior:

```typescript
test('creates an order and persists pending state', async ({ apiClient }) => {
  const createRes = await apiClient.post('/api/v1/orders', {
    data: { items: [{ sku: 'SKU-1', qty: 2 }] },
  });
  expect(createRes.status()).toBe(201);
  const created = await createRes.json();
  expect(created).toMatchObject({ status: 'pending', totalYen: 2000 });

  const fetchRes = await fetchOrderById(apiClient, created.id);
  expect(fetchRes.status()).toBe(200);
  expect(await fetchRes.json()).toMatchObject({ id: created.id, status: 'pending' });
});
```

---

## 3. Auth, RBAC & Error Contract Checks

Test both unauthenticated (`401`) and unauthorized cross-tenant/role (`403`) access, and confirm that rejected requests do **not** mutate persisted state:

```typescript
test('rejects order cancellation by another non-admin user', async ({ memberClient, otherUserClient }) => {
  const order = await createOrderViaApi(memberClient, { sku: 'SKU-1', qty: 1 });

  const cancelRes = await cancelOrderById(otherUserClient, order.id);
  expect(cancelRes.status()).toBe(403);
  expect(await cancelRes.json()).toMatchObject({ error: 'forbidden' });

  const verifyRes = await fetchOrderById(memberClient, order.id);
  expect((await verifyRes.json()).status).toBe('pending');
});
```

---

## 4. Idempotency & Concurrency Checks

When acceptance criteria specify idempotency keys or conflict handling:
- Re-send the same request with the same `Idempotency-Key` and assert the same resource ID / response without duplicate creation.
- Trigger conflicting transitions (e.g., cancelling an already-shipped order) and assert the documented status code (`409 Conflict` / `422`) and error code.

---

## 5. Test Data Isolation & Cleanup

- Generate unique identifiers per test (UUID / worker suffix) for emails, slugs, or keys.
- Prefer seeding prerequisites via fast API helpers or dedicated test fixtures rather than relying on pre-existing static database rows.
- Clean up created resources in `afterEach` / `finally` (or run against isolated per-worker schemas/databases) so tests remain independent under parallel execution.
