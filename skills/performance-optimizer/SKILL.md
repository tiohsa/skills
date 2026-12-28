---
name: performance-optimizer
description: Use when measuring and optimizing code, SQL, or N+1 bottlenecks locally with approval gates. Do not use for remote tuning or refactoring.
metadata:
  author: "skills-maintainers"
  tags:
    - performance
    - optimization
    - sql
    - benchmark
    - local-only
---

# Performance Optimizer Skill (performance-optimizer)

## Purpose

Optimize bottlenecks in code, SQL queries, I/O, and memory processing with minimal diffs based on reproducible measurements in a local development environment. Prevent unintended modifications through pre-change approval, and ensure specification compliance and safety through invariant verification and local testing.

## Prerequisites

- A local development environment with read/write access to the target source code and local test suite.
- Local-only database/API targets (`localhost`, `*.localhost`, `127.0.0.1`, `127.0.0.0/8`, `::1`, `:memory:`, or local `sqlite:`/`file:` URLs).
- Python 3.9+ to run the bundled `scripts/compare_bench.py` safety checker and benchmark comparator (invoke as `python3 scripts/compare_bench.py` from the skill directory, or `python3 skills/performance-optimizer/scripts/compare_bench.py` from the repository root).
- Output language boundary: match the output language to the user's input language.

## Rules and Prohibitions

- **Local Environment Only (Highest Priority)**:
  - Run tests, benchmarks, `EXPLAIN ANALYZE`, and profiling **only in a local development environment**.
  - In Phase 1, recommend plain `EXPLAIN` (no execution) for DML (`INSERT`/`UPDATE`/`DELETE`) and `SELECT`-only for `EXPLAIN ANALYZE`. Restrict `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` strictly to user-confirmed local PostgreSQL-like databases, and warn explicitly about triggers, `nextval()` sequence advances, non-transactional side effects, and SQL dialect differences (for example, MySQL/SQLite do not support identical transactional DML `EXPLAIN ANALYZE` rollback behavior).
  - Allowed connection targets are strictly limited to `localhost`, `*.localhost`, `127.0.0.1`, `127.0.0.0/8`, `::1` (`[::1]`), locally launched containers connected via loopback ports, `:memory:`, local `sqlite:` / `sqlite3:` / `sqlite+...:` / `file:` URLs (no remote authority), and local mocks/dummy data. Container names, Docker bridge IPs, non-loopback IPs, and Unix sockets are blocked by the safety check.
  - Connecting to remote, production, staging, or shared development environments (including read-only `SELECT` / `EXPLAIN` or load measurements) is **strictly prohibited**. If the target cannot be clearly confirmed as local, abort and request local verification settings or dummy data (Fail-Closed).
  - Do not read production configuration files (such as `.env.production`) or remote credentials/secrets.
- **Sensitive Data Redaction (`<REDACTED>`)**:
  - Never print raw credentials, passwords, tokens, API keys, PII, userinfo, or query-string secrets from local URLs, environment variables, logs, or reports—always replace them with `<REDACTED>`. Verify only scheme, host, and port when confirming local targets rather than echoing full DSNs.
- **Pre-Change Approval Required (File-Write Boundary)**:
  - Until explicit user approval is obtained (e.g., "approve", "OK", "apply"), **do not modify source files, SQL, or configuration files, apply patches, or execute optimization commands**. If unapproved or if revisions are requested, re-propose an alternative without modifying files.
- **Bounded Retry Cap**:
  - Execute at most **1 optimization attempt per approval cycle**. Any follow-up attempt or alternative after rollback or disproved hypothesis requires returning to Phase 1 and obtaining new approval.
- **Measurement First**: Do not apply optimization proposals without evidence from local profiling, benchmarks, execution plans, or clear complexity analysis.
- **No Auto-Installation**: Even if profilers or measurement tools are not installed, do not install them automatically; only provide installation instructions.
- **One Bottleneck at a Time**: Address the most impactful dominant bottleneck one at a time with minimal diffs.
- **Preserve Safety and Design**: Do not sacrifice parameterized queries, input validation, exception handling, existing public interfaces, module/layer boundaries, or project lint/type-check/test compliance for speed.

## Scripts

Treat [scripts/compare_bench.py](scripts/compare_bench.py) as a black-box CLI tool and run `--help` first to inspect exact flags and exit codes.

| Script | Purpose | Key Subcommands | Exit Codes |
| :--- | :--- | :--- | :--- |
| [scripts/compare_bench.py](scripts/compare_bench.py) | Local-only connection safety checker and deterministic Before/After benchmark comparator for JSON, CSV, and newline numeric text (Python 3.9+ stdlib only; redacts credentials/query secrets as `<REDACTED>`) | `--help`, `check` (`--target-url`, `--check-env`), `compare` (`before`, `after`, `--field`, `--unit`, `--format` `markdown`\|`json`, `--higher-is-better`) | `0` ok, `1` input/usage error, `2` remote, unverified, socket, or missing target blocked |

## Instructions

### Phase 1: Measurement & Proposal Formulation (No File Modifications)

#### Step 1: Local Environment Check and Baseline Capture
1. Before measurements or execution plan retrieval involving DB, API, or network connections, verify that the target URL and relevant process environment variables (`DATABASE_URL`, `DB_URL`, `REDIS_URL`, `API_BASE_URL`, `TARGET_URL`) point strictly to an allowed local target. Run `--help` first if unsure of options, then enforce the check via `bash`:
   ```bash
   python3 scripts/compare_bench.py --help
   python3 scripts/compare_bench.py check --check-env
   ```
   (From the repository root, use `skills/performance-optimizer/scripts/compare_bench.py`.) Abort immediately (Fail-Closed) if exit code `2` is returned. This step may be omitted for pure in-memory code/algorithm checks with no external connections.
2. Identify the dominant bottleneck from profiling results, execution plans, benchmark numbers, or static analysis of the target code.
3. If measurement data or data scale assumptions are insufficient, do not guess and rewrite; confirm the expected record count, target metrics, and local reproduction commands.

#### Step 2: Organize Invariants and Design Minimal Optimization
1. Explicitly document specifications that must not change before and after optimization (return values, sort order, rounding errors, exception behavior, transaction boundaries, side effects).
2. Design a minimal-diff proposal for the single dominant bottleneck:
   - **Code, Algorithms, Memory**: Eliminate unnecessary nested loops ($O(N^2) \to O(N)$), use streaming/pagination, reduce redundant calculations and excessive object creation/copying inside loops.
   - **SQL & DB Queries**: Batch-fetch or JOIN to resolve N+1 problems, use index-friendly conditions, reduce `SELECT *` and unnecessary full-table scans or sorts.
   - **I/O & Execution Control**: Parallelize independent external calls (with concurrency limits and timeouts; use mocks/stubs for local verification), introduce caching (specify TTL, invalidation conditions, and memory limits), and ensure proper closing of connections/resources.

#### Step 3: Present Proposal and Wait for Approval
1. Present the proposal using "A. Pre-Approval Format" and **stop processing here to wait for user approval**.

### Phase 2: Post-Approval Application and Local Verification

#### Step 4: Verify Existing Tests, Secure Baseline, and Apply Minimal Changes
1. If existing tests can be run locally, run them before making changes. **If any tests are already failing before changes, stop work and report them**.
2. If Phase 1 was performed with static analysis only and no numeric baseline was captured, capture the `<before>` measurement immediately before applying the change. **If this `<before>` baseline disproves the static hypothesis (for example, the suspected path is not actually a bottleneck), pause without modifying files and re-propose in Phase 1**. (If numeric benchmarks are not applicable, state `N/A` in Step 5.)
3. Apply only the minimal diff within the approved scope (**max 1 optimization attempt per approval cycle**). If new boundary tests or temporary benchmark scripts/data files are needed, include them in the Phase 1 approval scope, delete all temporary files after verification, and confirm they are removed before reporting completion.

#### Step 5: Local Verification, Rollback on Anomaly, and Result Report
1. Run existing tests and boundary tests (empty data, large data, error cases) locally to confirm no specification breakage.
2. Re-measure under the same local conditions as before (with multiple runs and warmup where possible), and compare `<before>` and `<after>` samples (JSON, CSV, or newline numeric text) using `compare_bench.py`:
   - Default (latency, lower is better): `(before - after) / before * 100%` (outputs `N/A` safely when `before <= 0`).
   - Throughput (`--higher-is-better`): `(after - before) / before * 100%` (outputs `N/A` safely when `before <= 0`).
3. **Rollback on Anomaly or Performance Regression**:
   - If any existing test fails, or if a regression is detected on P50 or P95 (`after > before` for lower-is-better latency; `after < before` with `--higher-is-better`), **do not make further ad-hoc fixes on your own**; roll back only the diff applied in Step 4.3 to its original state (if there are unrelated uncommitted changes or in a non-Git environment, do not overwrite the working tree; instead, present the rollback commands).
   - Confirm temporary benchmark files are deleted, report the failure cause, observed values, and rollback result, then return to Phase 1 for the next approach.
4. After verification is complete (and temporary files are confirmed deleted), report the results using "B. Post-Approval Format".

## Output Format

Match headings and confirmation prompts to the user's input language; for minor optimizations such as a single function, each item may be summarized concisely.

### A. Pre-Approval Format (Phase 1)
```markdown
#### 1. Bottleneck Cause
- Target location (`file_path:line_number`) and evidence (local measurements / execution plan / time complexity)

#### 2. Invariants (Behavior That Must Not Change)
- Return values, sort order, exception behavior, transaction boundaries, etc.

#### 3. Optimization Proposal (Minimal Diff)
- Goal of the change and expected improvement
- Before / After diff proposal

#### 4. Trade-offs and Risks
- Memory increase, cache consistency, impact on existing boundaries, alternatives

#### 5. Local Verification Plan After Approval
- Verification target (local target scheme/host/port only, credentials as `<REDACTED>`, test data conditions)
- Test / benchmark commands to be executed

> May I apply the above changes and proceed to local verification? (Please let me know if you would like any revisions or alternatives.)
```

### B. Post-Approval Format (Phase 2)
```markdown
#### 1. Applied Changes
- List of modified files and summary of applied diffs (if rolled back, state that and the current status)

#### 2. Local Verification Results
- Verification environment (local target scheme/host/port only, credentials as `<REDACTED>`, test data conditions)
- Test results (pass/fail of existing tests and boundary tests)
- Performance comparison (Before vs After measured values, unit/direction, and improvement rate or `N/A` if `before <= 0`)
- Cleanup check (confirm temporary benchmark files were deleted)

#### 3. Remaining Risks and Next Improvement Candidates
- Expected differences and items to check at production data scale, next priority bottleneck
```

## Examples

### Inspect Script CLI Options First

```bash
python3 scripts/compare_bench.py --help
# From repository root:
python3 skills/performance-optimizer/scripts/compare_bench.py --help
```

### Verify Local-Only Target Safety

```bash
python3 scripts/compare_bench.py check --check-env --target-url http://127.0.0.1:8000
```

### Compare Before and After Benchmark Samples

```bash
# Latency (lower is better, Markdown table):
python3 scripts/compare_bench.py compare before.json after.json --field duration_ms --unit ms

# Throughput (higher is better, JSON output):
python3 scripts/compare_bench.py compare before.csv after.csv --field rps --unit req/s --higher-is-better --format json
```

### Phase 1 Pre-Approval Output Example (Concise)

```markdown
#### 1. Bottleneck Cause
- `src/report.py:48`: `for row in rows:` scans `users` linearly per row ($O(N^2)$). Local baseline (`10,000` rows, `n=5`): P50 `412.500 ms`, P95 `438.200 ms`.
#### 2. Invariants
- Identical output records, order, and missing-user `None` handling.
#### 3. Optimization Proposal (Minimal Diff)
- Build `users_by_id = {u.id: u for u in users}` once before the loop ($O(N)$ lookup).
#### 4. Trade-offs and Risks
- Extra $O(U)$ dict memory for user lookup table; requires unique `u.id` (verified).
#### 5. Local Verification Plan After Approval
- Run `pytest tests/test_report.py` and re-benchmark with `compare_bench.py compare` on local dummy data (no external DSN).
> May I apply the above changes and proceed to local verification?
```

## Limitations

- **Local-Only**: Never connects to remote, production, staging, or shared development environments; `compare_bench.py` blocks remote hosts, bare container names, Docker bridge IPs, non-loopback IPs, Unix sockets, and missing targets (exit `2`).
- **Out of Scope**: Not for remote/production tuning or general behavior-changing refactoring.
- **Approval Gate & Attempt Cap**: Cannot edit source, SQL, or config files until the user explicitly approves the Phase 1 proposal; max 1 optimization attempt per approval cycle.
- **Redaction & No Auto-Install**: Redacts credentials/secrets/PII as `<REDACTED>` and never auto-installs missing profilers or benchmark tools.
- **Output Language Boundary**: Matches the user's input language.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `compare_bench.py` exits with code `2` | Remote, unverified, container-name, Docker bridge IP, Unix socket, or missing URL/env target | Point target URL/env vars strictly to `localhost`, `*.localhost`, `127.0.0.0/8`, `::1`, `:memory:`, or local `sqlite:`/`file:` (verify scheme/host/port without printing raw credentials) |
| `compare_bench.py` exits with code `1` | CLI usage error, missing file, invalid JSON/CSV/text, or empty/non-finite samples | Check `--help`, verify file paths and `--field`, and ensure at least 1 finite numeric sample in both files |
| Static hypothesis disproved by Step 4.2 baseline | Measured baseline shows the suspected path is not a bottleneck | Pause without modifying files and return to Phase 1 to re-propose |
| Existing tests fail or P50/P95 regresses | Optimization broke an invariant or worsened latency (`after > before`) / throughput (`after < before`) | Roll back only the Step 4.3 diff immediately, verify temp files are removed, report observed values, and return to Phase 1 |
