# Error Types and Prevention

Classify failures across four categories so postmortem countermeasures target the right structural layer.

## Table of Contents

- [Syntax Errors](#syntax-errors)
- [Runtime Errors](#runtime-errors)
- [Logic Errors](#logic-errors)
- [Resource Errors](#resource-errors)

---

## Syntax Errors

Violations of language grammar detected before execution (parsing or compilation).

- **Characteristics**: Execution fails immediately; tooling typically pinpoints the line or surrounding token.
- **Common Causes**: Unclosed delimiters (`()`, `{}`, `[]`), missing punctuation, misspelled keywords, inconsistent indentation.
- **Prevention**: Enforce formatters, linters, pre-commit hooks, and CI build/syntax checks. When reading syntax errors, inspect the line immediately preceding the reported line as well.

---

## Runtime Errors

Grammatically valid code that crashes or raises an unhandled exception under specific runtime states.

- **Characteristics**: Often triggered only by particular inputs, external responses, or concurrency states.
- **Common Patterns**:
  - **Null / undefined access**: Reading attributes or methods on `None` / `undefined` when optional fields are omitted (e.g., `input.bio.trim()` on partial payloads).
  - **Type mismatch**: Passing an incompatible value across an unvalidated boundary (e.g., string payload where an integer or enum is expected).
  - **Out-of-bounds / invalid lookup**: Indexing past collection length or assuming a map key always exists.
  - **Arithmetic domain error**: Dividing by an unguarded denominator (e.g., computing an average or ratio when `count == 0`).
- **Prevention**:
  - Validate inputs and schemas at system boundaries.
  - Check preconditions (`null`/`None`, empty collections, denominator > 0) explicitly.
  - Handle **specific** exception types cleanly. **Warning**: Never swallow exceptions in broad/generic `try-catch` (`except Exception: pass`) blocks—doing so hides failures, corrupts state silently, and delays detection. Preserve context, log redacted diagnostics (`<REDACTED>` for secrets/PII/user IDs), and fail loudly when safe recovery is impossible.

---

## Logic Errors

Code executes without crashing, yet produces incorrect results or violates business invariants.

- **Characteristics**: Hardest to detect automatically because no error message or stack trace is emitted.
- **Common Causes**: Off-by-one loop bounds, operator precedence mistakes, wrong variable scope or stale state, timezone/rounding mismatches, misunderstood specifications.
- **Example**:

```python
# Bug: operator precedence divides only 30 by 3 (result: 40.0)
average = 10 + 20 + 30 / 3

# Fixed: explicit grouping (result: 20.0)
average = (10 + 20 + 30) / 3
```

- **Prevention**: Write targeted unit/property tests covering invariants and boundary values, review domain specs explicitly, and verify intermediate state changes carefully.

---

## Resource Errors

Failures caused by exhausting system capacity, handles, stack space, or time budgets.

- **Characteristics**: Frequently worsen under load, scale growth, or degraded external dependencies.
- **Common Subtypes**:
  - **Memory leaks / OOM (`OutOfMemoryError`)**: Unbounded arrays/caches, unpaginated queries, or unreleased references.
  - **File descriptor / connection pool exhaustion**: Files, sockets, or DB connections opened without deterministic cleanup.
  - **Stack overflow (`StackOverflowError`)**: Deep or unbounded recursion lacking a reachable base case.
  - **Timeouts / lock contention**: Missing upstream timeouts, slow queries, or long-held DB transactions blocking concurrent callers.
- **Prevention**:
  - Close resources deterministically (`with`, `try/finally`, `defer`, `using`).
  - Bound memory and query sizes with pagination, streaming, and cache eviction/TTL.
  - Configure explicit timeouts, concurrency limits, and safe retry policies.
  - Ensure recursion has verified termination bounds (or rewrite iteratively).
  - Add load/scale tests and resource-saturation alerts.
