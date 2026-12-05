---
name: performance-optimizer
description: Use when optimizing code, SQL queries, N+1 issues, or local benchmarks. Measures locally first and requires approval before edits.
metadata:
  author: "agent-skills-installer"
  version: "1.0.0"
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
- Local-only database/API targets (`localhost`, `127.0.0.1`, `::1`, `:memory:`, or `sqlite:`/`file:` URLs).
- Python 3.9+ to run the bundled `scripts/compare_bench.py` safety checker and benchmark comparator.
- Match the output language to the user's input language.

## Rules and Prohibitions
- **Local Environment Only (Highest Priority)**:
  - Run tests, benchmarks, `EXPLAIN ANALYZE`, and profiling **only in a local development environment**.
  - In Phase 1, `EXPLAIN ANALYZE` must be `SELECT` only; for DML (`INSERT`/`UPDATE`/`DELETE`), run it inside `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;`.
  - Allowed connection targets are strictly limited to `localhost`, `*.localhost`, `127.0.0.1`, `127.0.0.0/8`, `::1` (`[::1]`), locally launched containers connected via loopback ports, `:memory:`, `sqlite:` / `sqlite3:` / `sqlite+...:` / `file:`, and local mocks/dummy data (container names, Docker bridge IPs, and Unix sockets are blocked by the safety check).
  - Connecting to remote, production, staging, or shared development environments (including read-only `SELECT` / `EXPLAIN` or load measurements) is **strictly prohibited**. If the target cannot be clearly confirmed as local, abort and request local verification settings or dummy data (Fail-Closed).
  - Do not read production configuration files (such as `.env.production`) or remote credentials/secrets, and never include them in output.
- **Pre-Change Approval Required (Pre-Application Gate)**:
  - Until explicit user approval is obtained (e.g., "approve", "OK", "apply"), **do not modify source files, SQL, or configuration files, apply patches, or execute optimization commands**. If unapproved or if revisions are requested, re-propose an alternative without modifying files.
- **Measurement First**: Do not apply optimization proposals without evidence from local profiling, benchmarks, execution plans, or clear complexity analysis.
- **No Auto-Installation**: Even if profilers or measurement tools are not installed, do not install them automatically; only provide installation instructions.
- **One Bottleneck at a Time**: Address the most impactful dominant bottleneck one at a time with minimal diffs.
- **Preserve Safety and Design**: Do not sacrifice parameterized queries, input validation, exception handling, existing public interfaces, module/layer boundaries, or project lint/type-check/test compliance for speed.

## Scripts

| Script | Purpose | Key Subcommands | Exit Codes |
| :--- | :--- | :--- | :--- |
| [compare_bench.py](scripts/compare_bench.py) | Local-only connection safety checker and deterministic Before/After benchmark comparator (Python stdlib only) | `check` (`--target-url`, `--check-env`), `compare` (`before`, `after`, `--field`, `--unit`, `--format`) | `0` ok, `1` input error, `2` remote target blocked |

## Instructions

### Phase 1: Measurement & Proposal Formulation (No File Modifications)

#### Step 1: Local Environment Check and Baseline Capture
1. Before measurements or execution plan retrieval involving DB, API, or network connections, directly verify that the target URL and relevant process environment variables (such as `DATABASE_URL`, `DB_URL`, `REDIS_URL`, `API_BASE_URL`, `TARGET_URL`) point strictly to an allowed local target under "Rules and Prohibitions". Abort immediately (Fail-Closed) if any non-local or unverified target is detected (can be omitted for pure code/algorithm measurements with no external connections). You can run `run_script("scripts/compare_bench.py", ["check", "--check-env"])` to enforce this check.
2. Identify the dominant bottleneck from profiling results, execution plans, benchmark numbers, or the target code.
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
2. If Phase 1 was performed with static analysis only and no numeric baseline was captured, capture the `<before>` measurement immediately before applying the change (if numeric benchmarks are not applicable, state N/A in Step 5).
3. Apply only the minimal diff within the approved scope. If new boundary tests or temporary benchmark scripts are needed, include them in the Phase 1 approval scope and delete temporary files after verification.

#### Step 5: Local Verification, Rollback on Anomaly, and Result Report
1. Run existing tests and boundary tests (empty data, large data, error cases) locally to confirm no specification breakage.
2. Re-measure under the same local conditions as before (with multiple runs and warmup where possible), and directly compare the `<before>` and `<after>` results by calculating sample count, P50, P95, mean, min, max, and improvement rate (`(before - after) / before * 100%`), e.g. via `run_script("scripts/compare_bench.py", ["compare", "before.json", "after.json"])`.
3. **Rollback on Anomaly or Performance Regression**:
   - If any existing test fails, or if a regression in the target latency metric (P50 or P95) is detected (`after > before`, i.e., negative improvement rate), **do not make further ad-hoc fixes on your own**; roll back only the diff applied in Step 4.3 to its original state (if there are unrelated uncommitted changes or in a non-Git environment, do not overwrite the working tree; instead, present the rollback commands).
   - Report the failure cause, observed values, and rollback result, then return to Phase 1 for the next approach.
4. After verification is complete, report the results using "B. Post-Approval Format".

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
- Verification target (local connection target, test data conditions)
- Test / benchmark commands to be executed

> May I apply the above changes and proceed to local verification? (Please let me know if you would like any revisions or alternatives.)
```

### B. Post-Approval Format (Phase 2)
```markdown
#### 1. Applied Changes
- List of modified files and summary of applied diffs (if rolled back, state that and the current status)

#### 2. Local Verification Results
- Verification environment (local connection target, test data conditions)
- Test results (pass/fail of existing tests and boundary tests)
- Performance comparison (Before vs After measured values and improvement rate)

#### 3. Remaining Risks and Next Improvement Candidates
- Expected differences and items to check at production data scale, next priority bottleneck
```

## Examples

### Verify Local-Only Target Safety

```python
run_script("scripts/compare_bench.py", ["check", "--check-env", "--target-url", "http://127.0.0.1:8000"])
```

### Compare Before and After Benchmark Samples

```python
run_script("scripts/compare_bench.py", ["compare", "before.json", "after.json", "--field", "duration_ms", "--unit", "ms"])
```

## Limitations

- **Local-Only**: Never connects to remote, production, staging, or shared development environments; `compare_bench.py` also blocks container names, Docker bridge IPs, and Unix sockets.
- **Approval Gate**: Cannot edit source, SQL, or config files until the user explicitly approves the Phase 1 proposal.
- **No Auto-Installation**: Does not install missing profilers or benchmark tools automatically.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `compare_bench.py` exits with code `2` | Remote, unverified, or missing URL/env target | Point target URL/env vars to `localhost`, `127.0.0.1`, `::1`, `:memory:`, or `sqlite:`/`file:` |
| `compare_bench.py` exits with code `1` | Missing file, invalid JSON/CSV, or empty/non-finite samples | Verify input paths, `--field` name, and ensure at least 1 finite numeric sample |
| Existing tests fail or latency regresses (`after > before`) | Optimization broke an invariant or added overhead | Roll back only the Step 4.3 diff immediately, report observed values, and return to Phase 1 |
