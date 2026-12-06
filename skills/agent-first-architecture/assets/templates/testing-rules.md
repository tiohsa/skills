---
title: Prevent AI Coding Agent Test Anti-Patterns
impact: CRITICAL
tags:
  - testing
  - quality
  - anti-patterns
---

# Prevent AI Coding Agent Test Anti-Patterns

Tests must verify observable behavior against `SPEC.md` (if used) or task/issue acceptance criteria rather than mirroring implementation details or relying on hollow assertions, excessive mocks, or bloated copy-paste blocks. Static test linters enforce the statically checkable rules (1, 3, and import/length proxies for 2 and 5) where supported by the stack's linter; anti-pattern 4 and semantic judgment are enforced via acceptance-criteria traceability and code review.

## 1. No Tautological Tests or Private Internal Imports

Test through the feature's public entrypoint (`index.*`, `public/*`, or inbound adapter), never by importing `internal/*` or duplicating internal formulas to compute expected values.

**Incorrect:**
```ts
import { calculateDiscountInternal } from "../internal/pricing";

test("calculates discount", () => {
  const price = 1000;
  expect(calculateDiscountInternal(price, 0.1)).toBe(price * (1 - 0.1));
});
```

**Correct:**
```ts
import { applyOrderDiscount } from "../index";

test("applies 10% member discount to eligible order total", () => {
  const result = applyOrderDiscount({ subtotalYen: 1000, tier: "member" });
  expect(result).toEqual({ totalYen: 900, discountYen: 100 });
});
```

## 2. No Excessive Mocking of Internal Modules

Only mock or stub external I/O boundaries (`adapters/outbound/` in Standard, or external I/O/network/clock wrappers in Lite/Brownfield). Never mock internal domain, application, or feature modules just to assert `toHaveBeenCalledWith`.

**Incorrect:**
```ts
vi.mock("../internal/stockChecker");
test("reserves stock", async () => {
  await reserveOrder({ sku: "A1", qty: 2 });
  expect(checkStock).toHaveBeenCalledWith("A1", 2);
});
```

**Correct:**
```ts
test("rejects reservation when available inventory is insufficient", async () => {
  const repo = createInMemoryInventoryRepo([{ sku: "A1", available: 1 }]);
  const useCase = createReserveOrderUseCase({ inventoryRepo: repo });
  await expect(useCase.execute({ sku: "A1", qty: 2 })).rejects.toThrow(InsufficientStockError);
});
```

## 3. No Hollow Assertions (`toBeDefined` / Bare `toThrow`)

Always assert concrete domain values, state transitions, and specific error classes or messages.

**Incorrect:**
```ts
test("creates user", async () => {
  const res = await createUser({ email: "user@example.com" });
  expect(res).toBeDefined();
  await expect(createUser({ email: "" })).rejects.toThrow();
});
```

**Correct:**
```ts
test("creates active user and rejects blank email with ValidationError", async () => {
  const user = await createUser({ email: "user@example.com" });
  expect(user).toMatchObject({ email: "user@example.com", status: "active" });
  await expect(createUser({ email: "" })).rejects.toThrowError(new ValidationError("email is required"));
});
```

## 4. Cover Boundary & Failure Cases (Not Only Happy Paths)

Every feature test suite must trace to `SPEC.md` or task/issue acceptance criteria and cover boundary/edge cases (empty collections, zero/negative boundaries, unauthorized access, timezone/month-end edges) alongside happy paths.

## 5. No Copy-Paste Test Bloat

Keep each test case focused on a single behavior (<= 5 assertions and <= 40 lines per test block). Extract shared setup into factories or helpers, and follow the first implemented feature's test structure rather than copying legacy monolithic test files.

**Incorrect:**
```ts
test("handles full order lifecycle", async () => {
  const created = await createOrder({ items: [{ sku: "A1", qty: 1 }] });
  expect(created.status).toBe("pending");
  const paid = await payOrder(created.id, { amountYen: 1000 });
  expect(paid.status).toBe("paid");
  const shipped = await shipOrder(created.id, { carrier: "yamato" });
  expect(shipped.status).toBe("shipped");
  const cancelled = await cancelOrder(created.id).catch((e) => e);
  expect(cancelled).toBeInstanceOf(OrderAlreadyShippedError);
  const refunded = await refundOrder(created.id, { amountYen: 500 });
  expect(refunded.refundedYen).toBe(500);
  const fetched = await getOrder(created.id);
  expect(fetched.status).toBe("partially_refunded");
});
```

**Correct:**
```ts
test("rejects cancellation once order is shipped", async () => {
  const order = await createShippedOrderFixture({ sku: "A1", qty: 1 });
  await expect(cancelOrder(order.id)).rejects.toThrow(OrderAlreadyShippedError);
});
```

Reference: `<path-to-first-implemented-feature>`
