---
name: performance-optimizer
description: Identify bottlenecks in code execution speed, SQL queries, time complexity, and memory usage based on local development measurements, and safely optimize them after obtaining approval for the proposed changes (never connect to remote or production environments). Use when asked for performance optimization, resolving N+1 problems, speeding up slow queries or heavy loops, or local benchmark comparisons. ローカル開発環境での計測に基づき、コードの実行速度、SQLクエリ、計算量、メモリ使用量のボトルネックを特定し、変更案の承認を得たうえで安全に最適化する（リモート・本番環境には接続しない）。パフォーマンス改善、N+1問題の解消、遅いクエリや重いループの高速化、ローカルベンチマーク比較（performance optimization, SQL query tuning, N+1, benchmark）を求められたときに使用する。
metadata:
  version: "1.0.0"
  tags:
    - performance
    - optimization
    - sql
    - benchmark
    - local-only
---

# Performance Optimizer Skill (performance-optimizer)

Optimize bottlenecks in code, SQL queries, I/O, and memory processing with minimal diffs based on reproducible measurements in a local development environment. Prevent unintended modifications through pre-change approval, and ensure specification compliance and safety through invariant verification and local testing.

## Scope and Prerequisites
- Match the output language to the user's input language.
- The helper script `<skill-dir>/scripts/compare_bench.py` (Python 3.9+) resides under this skill directory, not in the target repository's CWD. When using it, first check its arguments and usage with `python3 <skill-dir>/scripts/compare_bench.py --help` (on Windows, `python` or `py -3`) without reading the entire source file.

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

## Workflow

### Phase 1: Measurement & Proposal Formulation (No File Modifications)

#### Step 1: Local Environment Check and Baseline Capture
1. Before measurements or execution plan retrieval involving DB, API, or network connections, verify local connectivity using `python3 <skill-dir>/scripts/compare_bench.py check --target-url <URL>` or `check --check-env [VAR ...]`. `--check-env` inspects only process environment variables (defaulting to `DATABASE_URL`, `DB_URL`, `REDIS_URL`, `API_BASE_URL`, `TARGET_URL` when arguments are omitted; `.env` is not auto-loaded), with exit codes `0`=OK, `1`=input error, `2`=safety block (including target not found). Abort immediately if a non-local target is detected (can be omitted for pure code/algorithm measurements with no external connections).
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
2. Re-measure under the same local conditions as before (with multiple runs and warmup where possible), and aggregate using `python3 <skill-dir>/scripts/compare_bench.py compare <before> <after>` (specify `--field`, default `duration_ms`, and `--unit`, default `ms`, as needed; see `compare --help` for input format; outputs sample count, P50, P95, mean, min, max, and improvement rate).
3. **Rollback on Anomaly or Performance Regression**:
   - If any existing test fails, or if a regression in the target latency metric (`p50` or `p95`) is detected (`+X% (slower)` in Markdown output, or `improvement_pct < 0` in JSON output), **do not make further ad-hoc fixes on your own**; roll back only the diff applied in Step 4.3 to its original state (if there are unrelated uncommitted changes or in a non-Git environment, do not overwrite the working tree; instead, present the rollback commands).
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
