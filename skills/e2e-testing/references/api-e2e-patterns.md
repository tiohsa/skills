# API E2E Patterns (REST / GraphQL / RPC)

## Table of Contents
1. [End-to-End API Scope & Boundaries](#1-end-to-end-api-scope--boundaries)
2. [Protocol-Specific Contracts (REST / GraphQL / RPC)](#2-protocol-specific-contracts-rest--graphql--rpc)
3. [State Lifecycle & Persistence Verification](#3-state-lifecycle--persistence-verification)
4. [Auth, RBAC & Security Boundaries](#4-auth-rbac--security-boundaries)
5. [Idempotency & Concurrency Checks](#5-idempotency--concurrency-checks)
6. [Test Data Isolation, Cleanup & External Boundaries](#6-test-data-isolation-cleanup--external-boundaries)

---

## 1. End-to-End API Scope & Boundaries

API E2E tests exercise the real HTTP/GraphQL/RPC stack (routing, auth middleware, validation, domain logic, database persistence, serialization) through public endpoints without mocking internal services.

- **Control boundary:** HTTP requests (method, path, query, headers, body), GraphQL queries/mutations, RPC messages/metadata.
- **Verification targets:** Status codes (HTTP / gRPC), headers (`Content-Type`, cache, rate-limit), response schema and concrete values, DB persistence / observable state transitions, and external side effects (e.g., event emission).
- **Test in API E2E:**
  - Primary resource lifecycles (`create -> get -> update -> delete` and state transitions)
  - Auth (`401`), RBAC/cross-tenant isolation (`403`), and **non-destructive rejection** (state stays unchanged)
  - Public API contracts (schemas, required fields, error response formats)
  - Idempotency (`Idempotency-Key`), conflict handling (`409 Conflict` / optimistic locking), and transaction integrity
- **Delegate to unit tests:**
  - Complex pure calculation logic and exhaustive input validation permutations
  - Internal class decomposition or ORM query call counts
- **Reuse existing clients:** Search repository-local typed API clients, auth helpers, and data factories before creating new ones; avoid scattering raw `fetch` or `axios` calls across specs.

---

## 2. Protocol-Specific Contracts (REST / GraphQL / RPC)

Enforce strict schema/contract assertions matching OpenAPI, GraphQL Schema, or Protobuf definitions; never rely on `toBeDefined()` or status-code-only checks.

- **REST:** Assert exact HTTP status codes, `Content-Type` / required headers, and concrete domain fields or error codes (e.g., `{ error: 'forbidden' }`).
- **GraphQL:** HTTP `200` can still contain application errors — **always assert `payload.errors`** (`undefined` on success; concrete `extensions.code` and `path` on failure).
- **RPC (gRPC, etc.):** Assert dedicated status codes (`UNAUTHENTICATED`, `PERMISSION_DENIED`, `FAILED_PRECONDITION`), trailers/metadata, and Protobuf schema compatibility.

```typescript
// GraphQL success: HTTP 200 alone is insufficient
const okRes = await apiClient.post('/graphql', { data: { query: CREATE_ORDER_MUTATION, variables } });
expect(okRes.status()).toBe(200);
const okPayload = await okRes.json();
expect(okPayload.errors).toBeUndefined();
expect(okPayload.data.createOrder).toMatchObject({ status: 'pending' });

// GraphQL error: assert extensions.code and path
const errRes = await otherUserClient.post('/graphql', { data: { query: CANCEL_ORDER_MUTATION, variables } });
expect(errRes.status()).toBe(200);
const errPayload = await errRes.json();
expect(errPayload.errors[0]).toMatchObject({
  path: ['cancelOrder'],
  extensions: { code: 'FORBIDDEN' },
});
```

---

## 3. State Lifecycle & Persistence Verification

Verify end-to-end persistence by chaining public API calls within one coherent behavior. Avoid direct DB reads by default so tests do not couple to table schemas; reserve direct DB inspection strictly for side effects unobservable via public APIs (e.g., audit logs, internal queues):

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

## 4. Auth, RBAC & Security Boundaries

Use dedicated role/tenant client fixtures (unauthenticated, member, cross-tenant user, admin) to test `401` and `403` boundaries concisely, and confirm rejected requests do **not** mutate persisted state:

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

**Secret hygiene:** Never hardcode API keys, JWTs, or passwords in test files; read them from environment variables or auth fixtures, and redact any logged values with `<REDACTED>`.

---

## 5. Idempotency & Concurrency Checks

When acceptance criteria specify idempotency keys or conflict handling:
- Re-send the same request with the same `Idempotency-Key` and assert the same resource ID / response without duplicate creation.
- Trigger conflicting transitions (e.g., cancelling an already-shipped order or stale optimistic-lock version) and assert the documented status code (`409 Conflict` / `422`), domain error code, and that a subsequent `GET` confirms persisted state remains unchanged.

---

## 6. Test Data Isolation, Cleanup & External Boundaries

- Generate unique identifiers per test/worker (UUID or worker suffix) for emails, slugs, or keys.
- Prefer seeding prerequisites via fast API helpers or dedicated test fixtures rather than relying on pre-existing static database rows.
- Clean up created resources in `afterEach` / `finally` (or run against isolated per-worker schemas/databases) so tests remain independent under parallel execution.
- **Stub external third-party boundaries only:** Keep internal services, repositories, and the database real; stub or mock only uncontrollable external providers (payment gateways, email/SMS delivery, partner APIs).
