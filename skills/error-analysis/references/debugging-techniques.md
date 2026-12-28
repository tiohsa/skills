# Debugging Techniques (Postmortem Context)

Concise techniques for reading supporting artifacts (stack traces, logs, and regression history) during a postmortem RCA. For active live repository triage, use `bug-investigator`.

## Table of Contents

- [Stack Trace Analysis](#stack-trace-analysis)
- [Log Analysis](#log-analysis)
- [Binary Search Debugging](#binary-search-debugging)
- [Rubber Duck Debugging](#rubber-duck-debugging)

---

## Stack Trace Analysis

Read the call chain captured at failure time to locate the throwing frame:

1. **Find the origin frame**: Frame order varies by runtime (Python prints the throw site at the bottom; JavaScript/Java print it at the top).
2. **Locate application code**: Skip framework/library internals first and inspect the closest frame owned by your application.
3. **Read the error type and message**: Pair the exception class with the failing operation and state.

```text
Traceback (most recent call last):
  File "main.py", line 15, in <module>
    process_data(payload)
  File "main.py", line 8, in process_data      # application frame
    return calculate_ratio(items)
  File "utils.py", line 42, in calculate_ratio # origin application frame
    return total / count
ZeroDivisionError: division by zero            # failure reason
```

**Postmortem takeaway**: Frame `utils.py:42` shows `count` reached `0` without an upstream empty-input guard.

---

## Log Analysis

Ground causal claims in structured logs rather than memory or assumptions.

### Log Levels
- **ERROR**: Failure requiring immediate attention or alerting.
- **WARN**: Unexpected or degraded state that allowed execution to continue.
- **INFO**: Key lifecycle milestones (job start/stop, state transitions).
- **DEBUG**: Detailed diagnostic context (development or temporary investigation only).

### Structured Logging & Redaction

Use structured loggers instead of ad-hoc `print` statements, and **never log raw credentials, tokens, passwords, PII, user IDs, or sensitive variable/state payloads**. Use opaque correlation IDs and replace sensitive fields with `<REDACTED>`.

```python
# Unsafe: dumps raw object state and potential PII/secrets
print(f"User: {user}")

# Safer: structured event with correlation ID and redacted identity
logger.info(
    "Login attempt failed",
    extra={"request_id": request_id, "account": "<REDACTED>", "reason": "invalid_token"},
)
```

### Safe Context Fields to Include
- Timestamp (UTC, millisecond precision)
- Correlation / request / trace ID
- Redacted identifiers and non-sensitive operational metadata (status code, retry count, duration, sanitized error class)

---

## Binary Search Debugging

Halve the search space when tracing a failure across long pipelines or commit ranges:

1. **Define bounds**: Identify a known good point (`A`) and a failing point (`B`).
2. **Inspect the midpoint (`M`)**:
   - Failure already present at `M` -> defect is in `A..M`.
   - State still valid at `M` -> defect is in `M..B`.
3. **Repeat** until the failing step or commit is isolated.

### Regression Bisection (`git bisect`)

> **Guardrail**: `git bisect` mutates checkout state. Obtain **explicit user approval before running it**, and always run **`git bisect reset`** afterward to restore the original branch/HEAD.

```bash
git bisect start
git bisect bad              # known failing commit
git bisect good <commit>    # known working commit
# Repeat check at each checked-out commit:
git bisect good             # or: git bisect bad
# Always restore the workspace when finished:
git bisect reset
```

---

## Rubber Duck Debugging

Explain the failure and expected control flow line by line in plain language. Shifting from scanning code to articulating assumptions often exposes hidden preconditions, skipped branches, or flawed invariants.
