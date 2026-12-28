# Situation-Specific Debugging & Isolation Playbook

Consult this reference during Step 2 (Systematic Isolation) and when drafting "Next Actions" in Pattern B.

---

## 1. Binary Search to Narrow the Scope

For long execution pipelines or large commit histories, halve the search space instead of scanning linearly.

- **Execution Path Bisection**:
  - Check data state at a midpoint (e.g., between Controller, Service, and Repository, or before/after a transformation step).
  - If the state is already corrupted at the midpoint, focus on the **first half**; if valid, focus on the **second half**.
- **Commit History Bisection (`git bisect`)**:
  - Effective for regressions where it is unclear when the feature broke.
  - Identify a known working commit (`good`) and a failing commit (`bad`), then pair with a reproduction test to pinpoint the exact introducing commit (follow Level 2 approval rules before running, run `git bisect reset` afterward to restore the workspace, or propose the command in Next Actions).

---

## 2. External Integrations (API / DB): Boundary Observation

Inspect how data transforms across system boundaries (Frontend, Backend, Database, External APIs) to separate the fault into one of three domains:

| Fault Domain | Artifacts & Signals to Inspect |
| :--- | :--- |
| **Invalid Input Data** | Browser DevTools (Network tab) request payload, API gateway/request logs, headers, auth/permission context |
| **Faulty Processing Logic** | Validation rules, type conversions, serialization/deserialization, transaction boundaries, exception handling |
| **Output / Interpretation Mismatch** | SQL logs and query results, external API response status/body, frontend parsing and rendering logic |

---

## 3. Input-Specific Failures: Boundary Values & Edge Cases

When an issue occurs only with specific records or user inputs, diff the failing input against a working input and prioritize these edge cases:

- **Empty / Missing**: Empty string (`""`), whitespace-only strings, empty arrays (`[]`), `null` / `undefined`, omitted optional keys
- **Numeric Boundaries**: `0`, negative numbers, floating-point precision loss, max integer / overflow, division by zero
- **Strings & Formatting**: Max length exceeded, multibyte characters / emojis, special characters (unescaped quotes, newlines), case sensitivity
- **Date & Timezone**: UTC vs. local timezone mismatches, day/month/year rollovers, leap years, daylight saving time transitions

---

## 4. Intermittent / Low-Reproducibility Issues: Fix State & Timing

When a symptom happens sporadically or only under load, prioritize non-deterministic factors:

- **Common Suspects**:
  - Asynchronous race conditions (missing `await`, unsynchronized shared state updates)
  - Stale cache entries or cache invalidation timing mismatches (browser, CDN, app, Redis)
  - Network latency, timeouts, or duplicate execution caused by retries
  - Resource exhaustion (memory pressure, DB connection pool exhaustion, row/table lock contention)
- **Recommended Isolation Actions (Pattern B)**:
  - Correlate logs using **millisecond-precision timestamps, request IDs, and thread/process IDs** to reconstruct concurrency and execution order.
  - Eliminate variables one by one (disable caching, fix concurrency to 1, mock external dependencies) to establish a deterministic reproduction.

---

## 5. Designing Minimal Reproduction Steps

When proposing Level 2 verification or asking the user for reproduction details, strip away unrelated UI steps and data fields to reach the **shortest 100%-reproducible input or sequence**. The exact point where removing a condition stops the failure often reveals the root cause directly.
