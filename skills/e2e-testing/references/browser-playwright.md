# Browser E2E Patterns (Playwright)

## Table of Contents
1. [Locator Priority](#1-locator-priority)
2. [Page Object Model (POM) & Component Reuse](#2-page-object-model-pom--component-reuse)
3. [Observing Live UI with `playwright-cli`](#3-observing-live-ui-with-playwright-cli)
4. [Web-First Assertions & Loading States](#4-web-first-assertions--loading-states)
5. [Network & GraphQL Verification](#5-network--graphql-verification)

---

## 1. Locator Priority

Select locators in strict order of user-facing resilience:

1. **Role & Accessible Name:** `page.getByRole('button', { name: 'Save' })`
2. **Form Label / Placeholder:** `page.getByLabel('Email')`
3. **Visible Text (scoped to a region/dialog):** `dialog.getByText('Confirm')`
4. **Explicit Test ID (only when semantic roles are insufficient):** `page.getByTestId('order-total')`

Ban XPath and fragile CSS class/structural selectors (e.g., `div[class^='Header_']`, `:nth-child(3)`). Scope locators to containers before using `.first()`.

---

## 2. Page Object Model (POM) & Component Reuse

- Search existing Page Objects and component helpers before adding new locators.
- Keep static elements as properties and dynamic elements (e.g., row by ID) as methods.
- Encapsulate multi-step UI interactions and responsive (`isMobile`) branching inside Page Objects so spec files express user intent cleanly.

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

## 3. Observing Live UI with `playwright-cli`

- When `playwright-cli` is available and selectors or navigation steps are uncertain, open the live page and inspect its snapshot/flow first rather than guessing DOM structure.
- Treat `playwright-cli` as an **observation and debugging tool**; always author final `.spec.ts` files following repository POM, fixture, and `AGENTS.md` conventions instead of leaving raw generated scripts.

---

## 4. Web-First Assertions & Loading States

Use Playwright's auto-waiting assertions instead of manual timeouts:

```typescript
await expect(page.getByRole('progressbar')).toBeHidden();
await expect(page.getByRole('alert')).toHaveText('Order confirmed');

// Focus & accessibility checks
const emailInput = page.getByLabel('Email');
await expect(emailInput).toBeFocused();
await expect(emailInput).toHaveAttribute('aria-describedby', /email-error/);
```

Click before filling inputs that initialize state on focus (such as custom select/combobox widgets).

---

## 5. Network & GraphQL Verification

Register `waitForResponse` **before** triggering the user action to prevent race conditions:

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
