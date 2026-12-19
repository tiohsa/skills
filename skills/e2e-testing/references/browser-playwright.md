# Browser E2E Patterns (Playwright)

## Table of Contents
1. [Scope & Boundaries (What to Test vs. Delegate)](#1-scope--boundaries-what-to-test-vs-delegate)
2. [Locator Priority](#2-locator-priority)
3. [Page Object Model (POM) & Component Reuse](#3-page-object-model-pom--component-reuse)
4. [Observing Live UI with `playwright-cli`](#4-observing-live-ui-with-playwright-cli)
5. [Web-First Assertions & Loading States](#5-web-first-assertions--loading-states)
6. [Network & GraphQL Verification](#6-network--graphql-verification)
7. [Auth Shortcuts, Data Isolation & Third-Party Stubbing](#7-auth-shortcuts-data-isolation--third-party-stubbing)
8. [CI Determinism, Debuggability & Flake Quarantine](#8-ci-determinism-debuggability--flake-quarantine)

---

## 1. Scope & Boundaries (What to Test vs. Delegate)

- **Control boundary:** DOM interactions, URL navigation, HTTP inputs, and viewport/device state.
- **Verification targets:** Visual state, screen transitions, accessibility state (focus, ARIA attributes), API request/response payloads, and DB persistence.
- **Test in Browser E2E:**
  - Critical user journeys (signup, login, checkout, key create/edit flows)
  - Authentication/authorization flows and UI permission controls
  - Complex UI interactions (multi-step forms, drag and drop, modal flows)
  - Frontend + real API integration, cross-browser, and responsive layouts
- **Delegate to unit/component tests:**
  - Pure logic and calculation branches
  - Exhaustive form validation boundary permutations and error matrices
  - Internal component state, private variables, and Shadow DOM implementation details

---

## 2. Locator Priority

Select locators in strict order of user-facing resilience:

1. **Role & Accessible Name:** `page.getByRole('button', { name: 'Save' })`
2. **Form Label:** `page.getByLabel('Email')`
3. **Visible Text (scoped to a region/dialog):** `dialog.getByText('Confirm')`
4. **Explicit Test ID (only when semantic roles or labels are ambiguous, following a documented naming convention):** `page.getByTestId('order-total')`

Ban XPath and fragile CSS class/DOM hierarchy selectors (e.g., `//div[2]/button`, `div[class^='Header_']`, `.btn-primary`, `:nth-child(3)`). Do not silence strict-mode violations (multiple matches) with `.first()` or `.nth()`; scope locators to a parent landmark, dialog, or row (`region`, `dialog`, `row`) instead.

---

## 3. Page Object Model (POM) & Component Reuse

- Search existing Page Objects, helpers, and repository E2E tips before creating new ones; never inline raw locators in spec files.
- Keep static elements as properties and dynamic elements (e.g., row by ID) as methods.
- Encapsulate multi-step UI interactions and responsive (`isMobile`) branching inside Page Objects so spec files express user intent cleanly.
- **Keep assertions (`expect`) in test files**, not inside Page Objects, so failure locations remain readable in specs.
- Keep each test scoped to **one user scenario** (multiple assertions verifying UI state + API payload for that same scenario are encouraged).

```typescript
import type { Locator, Page, Response } from '@playwright/test';

export class CheckoutPage {
  readonly page: Page;
  readonly submitButton: Locator;
  readonly confirmationBanner: Locator;

  constructor(page: Page) {
    this.page = page;
    this.submitButton = page.getByRole('button', { name: 'Place Order' });
    this.confirmationBanner = page.getByRole('status');
  }

  async goto(): Promise<void> {
    await this.page.goto('/checkout');
    await this.submitButton.waitFor({ state: 'visible' });
  }

  waitForOrderCreation(): Promise<Response> {
    return this.page.waitForResponse(
      (res) => res.url().endsWith('/api/v1/orders') && res.request().method() === 'POST',
    );
  }
}
```

---

## 4. Observing Live UI with `playwright-cli`

- When `playwright-cli` is available and selectors or navigation steps are uncertain, open the live page and inspect its snapshot/flow first rather than guessing DOM structure.
- Treat `playwright-cli` as an **observation and debugging tool**; always author final `.spec.ts` files following repository POM, fixture, and `AGENTS.md` conventions instead of leaving raw generated scripts.

---

## 5. Web-First Assertions & Loading States

Use Playwright's auto-waiting assertions (`toBeVisible()`, `toBeEnabled()`, `toHaveURL()`) instead of fixed sleeps:

```typescript
await expect(page.getByRole('progressbar')).toBeHidden({ timeout: 30_000 });
await expect(page.getByRole('button', { name: 'Submit' })).toBeEnabled();
await expect(page).toHaveURL(/\/orders\/[0-9a-f-]{36}$/i);
await expect(page.getByRole('alert')).toHaveText('Order confirmed');

// Focus & accessibility checks
const emailInput = page.getByLabel('Email');
await expect(emailInput).toBeFocused();
await expect(emailInput).toHaveAttribute('aria-describedby', /email-error/);
```

Click before filling inputs that initialize state on focus (such as custom select/combobox widgets), and wrap multi-step flows with reusable helpers.

---

## 6. Network & GraphQL Verification

Register `waitForResponse` **before** triggering the user action to prevent race conditions, then assert status codes and domain payloads:

```typescript
const logStepPromise = page.waitForResponse((res) => {
  if (!res.url().includes('/graphql')) return false;
  return (res.request().postData() ?? '').includes('logUserStep');
});

await page.getByRole('button', { name: 'Programming' }).click();

const response = await logStepPromise;
expect(response.status()).toBe(200);
const payload = await response.json();
expect(payload.errors).toBeUndefined();
```

---

## 7. Auth Shortcuts, Data Isolation & Third-Party Stubbing

- **Auth shortcuts:** Reuse authenticated sessions via API authentication, `storageState`, or custom fixtures instead of repeating UI login in every test.
- **Per-test data isolation:** Run each test in a fresh browser context with unique API-seeded data and independent cleanup so suites remain parallel-safe and order-independent.
- **Stub external third parties:** Stub or mock payment, email, SMS, and other external providers in PR E2E suites instead of hitting live sandboxes.
- **Pair with API tests:** Pair critical browser journeys with API tests on key endpoints so failures can be isolated quickly between frontend and backend.

---

## 8. CI Determinism, Debuggability & Flake Quarantine

- **Pin execution environment:** Standardize containers/browser revisions and specify explicit `viewport` and `locale` to prevent local/CI/OS rendering drift.
- **Capture artifacts on failure:** Retain traces, screenshots, and videos on failure only, and structure flows with `test.step` for step-level failure localization.
- **Tier suites by speed and dependencies:** Tag slow or externally-dependent specs out of default PR runs and execute full suites on `main` merge or nightly schedules.
- **Quarantine flakes immediately:** Move repeatedly flaky tests out of blocking suites until root-caused and fixed; never mask instability by simply raising retry counts.
