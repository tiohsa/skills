# CLI, Batch & Async / Event-Driven E2E Patterns

## Table of Contents
1. [CLI & Batch E2E Pattern](#1-cli--batch-e2e-pattern)
2. [Async & Event-Driven E2E Pattern](#2-async--event-driven-e2e-pattern)
3. [Bounded Polling Instead of Fixed Sleeps](#3-bounded-polling-instead-of-fixed-sleeps)
4. [Observability & Trace-Based Verification](#4-observability--trace-based-verification)

---

## 1. CLI & Batch E2E Pattern

Execute the compiled or runnable CLI entrypoint as a child process inside an isolated temporary working directory and assert **exit code**, **stdout/stderr**, and **file/DB side effects**:

```typescript
import { execFile } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);

test('exports filtered CSV report to output path and exits 0', async () => {
  const workDir = await mkdtemp(join(tmpdir(), 'cli-e2e-'));
  try {
    const outFile = join(workDir, 'report.csv');
    const { stdout, stderr } = await execFileAsync('node', ['dist/cli.js', 'export', '--out', outFile], {
      cwd: workDir,
      timeout: 15_000,
    });
    expect(stderr).toBe('');
    expect(stdout).toContain('Exported 2 rows');
    const csv = await readFile(outFile, 'utf8');
    expect(csv).toContain('id,status\n');
  } finally {
    await rm(workDir, { recursive: true, force: true });
  }
});
```

For error cases, assert non-zero exit code, actionable stderr message, and no partial/corrupt output file left behind.

---

## 2. Async & Event-Driven E2E Pattern

For webhooks, queues, background workers, or multi-step pipelines:
1. Trigger the inbound event or job with a unique correlation ID.
2. Wait deterministically for the observable terminal state (DB record, status endpoint, webhook sink, or dead-letter queue) using bounded polling.
3. Verify idempotency when the same event/webhook ID is delivered twice (no duplicate side effects).

---

## 3. Bounded Polling Instead of Fixed Sleeps

Never use `sleep(5000)` to wait for background jobs. Use a bounded poll loop with an explicit timeout and interval:

```typescript
export async function pollUntil<T>(
  fn: () => Promise<T>,
  predicate: (value: T) => boolean,
  options: { timeoutMs?: number; intervalMs?: number; label?: string } = {},
): Promise<T> {
  const { timeoutMs = 10_000, intervalMs = 200, label = 'condition' } = options;
  const deadline = Date.now() + timeoutMs;
  let lastValue: T | undefined;

  while (Date.now() < deadline) {
    lastValue = await fn();
    if (predicate(lastValue)) return lastValue;
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  throw new Error(`Timed out after ${timeoutMs}ms waiting for ${label}; last value: ${JSON.stringify(lastValue)}`);
}
```

---

## 4. Observability & Trace-Based Verification

When testing multi-step async workflows or AI agent pipelines where intermediate steps matter:
- Propagate a unique trace/correlation ID through the request.
- Assert on captured OpenTelemetry spans or structured trace logs (e.g., expected tool/step invocation, order, and error-free completion) alongside the final observable output.
