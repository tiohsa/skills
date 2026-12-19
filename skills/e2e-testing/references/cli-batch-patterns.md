# CLI & Batch E2E Patterns

## Table of Contents
1. [CLI & Batch Scope & Boundaries](#1-cli--batch-scope--boundaries)
2. [CLI & Batch Best Practices & Subprocess Pattern](#2-cli--batch-best-practices--subprocess-pattern)

---

## 1. CLI & Batch Scope & Boundaries

CLI and batch E2E tests execute the real compiled or runnable entrypoint as a child process rather than calling internal handler functions directly.

- **Control boundary:** Subprocess invocation, CLI args/flags, `stdin`, `env`, `cwd`, input files, and signals.
- **Verification targets (the Tripartite Contract):** Exit code (`0` vs. specific non-zero code), `stdout`/`stderr` separation, and environmental side effects (filesystem/DB changes, plus absence of partial or corrupt output files on failure).
- **Test in CLI / Batch E2E:**
  - Core subcommands and flag workflows
  - Config precedence (`CLI flags > env vars > config file > defaults`)
  - `stdin`/`stdout` piping and structured output (`--json`) contracts
  - Error contracts (missing args, invalid input, missing file, permission denied -> non-zero exit + actionable `stderr` + no partial output)
  - Batch idempotency / safe re-runnability and real file/DB side effects
- **Delegate to unit tests:**
  - Exhaustive flag/parser combinatorics
  - Internal formatting helpers and pure calculation branches

---

## 2. CLI & Batch Best Practices & Subprocess Pattern

- **Use argument arrays, not shell strings:** Invoke via `execFile` / `spawn` (never `exec` with string interpolation) to prevent quoting bugs and shell injection.
- **Reuse the repository's CLI harness:** Match existing tooling (`bats`, or the repo's `child_process`/`subprocess` helper) rather than introducing ad-hoc runners.
- **Isolate workspace and environment per test:** Create a fresh `cwd`/temp directory with `mkdtemp` (cleaned up in `finally`), point `HOME` and `XDG_CONFIG_HOME` to it, and construct `env` with minimal/whitelisted overrides (`NO_COLOR: '1'`, `TZ: 'UTC'`) so host `PATH`, configs, credentials, or proxy settings never leak.
- **Control time, timeouts, and interactivity:** Pin reference dates (e.g., `--date`) alongside `TZ=UTC` for date-sensitive batches, always set an explicit `timeout`, and drive interactive commands via `--yes` / `--no-input` flags or piped `stdin` to avoid TTY flakiness and hung CI jobs.
- **Assert the Tripartite Contract:** On happy paths, verify exit `0`, empty `stderr`, concrete file/DB side effects, and parse structured output (`JSON.parse(stdout)`) where supported instead of brittle prose regexes. On error paths, assert the expected non-zero exit code, actionable `stderr`, and absence of partial/corrupt output files.
- **Diagnostic failures & secret hygiene:** Log `exitCode`, `stdout`, `stderr`, and the invoked command on assertion failure for quick triage; inject secrets via test env vars or local containers and redact logged values with `<REDACTED>`.
- **Batch idempotency:** Re-running a batch job on identical input must not duplicate records/rows, and mid-run failures must leave no corrupt output behind.

**Incorrect (in-process handler call — skips packaging, arg parsing, exit codes, and stream separation):**
```typescript
import { runExport } from '../src/commands/export';
await runExport({ out: 'report.csv' });
```

**Correct (spawn built entrypoint and verify the Tripartite Contract):**
```typescript
import { execFile } from 'node:child_process';
import { access, mkdtemp, readFile, rm } from 'node:fs/promises';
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
      env: { ...process.env, NO_COLOR: '1', TZ: 'UTC', HOME: workDir, XDG_CONFIG_HOME: workDir },
    });
    expect(stderr).toBe('');
    expect(stdout).toContain('Exported 2 rows');
    const csv = await readFile(outFile, 'utf8');
    expect(csv).toContain('id,status\n');
  } finally {
    await rm(workDir, { recursive: true, force: true });
  }
});

test('exits non-zero without writing partial output when input is missing', async () => {
  const workDir = await mkdtemp(join(tmpdir(), 'cli-e2e-err-'));
  try {
    const outFile = join(workDir, 'report.csv');
    const err = await execFileAsync('node', ['dist/cli.js', 'export', '--in', 'missing.csv', '--out', outFile], {
      cwd: workDir,
      timeout: 15_000,
      env: { ...process.env, NO_COLOR: '1', TZ: 'UTC', HOME: workDir, XDG_CONFIG_HOME: workDir },
    }).catch((e) => e);
    expect(err.code).toBe(1);
    expect(err.stderr).toContain('missing.csv');
    await expect(access(outFile)).rejects.toMatchObject({ code: 'ENOENT' });
  } finally {
    await rm(workDir, { recursive: true, force: true });
  }
});
```
