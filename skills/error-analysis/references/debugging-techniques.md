# Debugging Techniques (Postmortem Context)

Concise techniques for reading supporting artifacts (stack traces, logs, and regression history) during a postmortem RCA. For active live repository triage, use `bug-investigator`.

## Table of Contents

- [Stack Trace Analysis](#stack-trace-analysis)
- [Log Analysis](#log-analysis)
- [Interpreting Regression History](#interpreting-regression-history)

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

## Interpreting Regression History

Review already-collected regression artifacts attached to the postmortem rather than running live debugging commands:

- **Commit diffs & PR summaries**: Align the failure start time with merged changes, focusing on modified boundaries, configs, or dependencies.
- **Prior `git bisect` outputs**: When triage already recorded a first bad commit, inspect that commit's diff and verify which test or invariant failed to catch it.
- **Known-good vs. known-bad snapshots**: Compare config, payload shape, or runtime versions between the last healthy point and the failing event (marking missing evidence as unverified).

> **Boundary**: This skill is read-only / chat-only. Do not run `git bisect` or perform active repository triage here—defer those tasks to `bug-investigator`.
