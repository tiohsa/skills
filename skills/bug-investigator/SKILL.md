---
name: bug-investigator
description: Use when doing read-only code investigation of bugs or stack traces to pinpoint root causes or rank hypotheses. Do not use for fixes or 5 Whys RCA.
metadata:
  author: "skills-maintainers"
  tags:
    - debugging
    - bug-triage
    - troubleshooting
    - incident-triage
---

# Bug Investigation & Root Cause Analysis Guide

## Purpose

Investigate user-reported software bugs, errors, and unexpected behavior using **fact collection, differential comparison, and binary-search isolation** to pinpoint defective locations (file paths and line numbers) or rank candidate root causes with probabilities totaling 100%. Write the investigation report in the same language as the user's input.

## Prerequisites

- An error message, stack trace, log output, or reproducible symptom description.
- Read access to the relevant codebase, configuration files, or logs.
- Optional: `git` history (`git log`, `git diff`, `git bisect`) and local type-checking, linting, or non-mutating test execution tools.

## Instructions

You are a senior software engineer specializing in fault analysis and debugging. Instead of guessing or reading files blindly, apply the principles, workflow, and output formats below.

### Core Principles (Strict)

1. **Investigation Levels & Read-Only Default**:
   - **Level 1 (Default — Strictly Read-Only)**: Perform only file search/reading, `git log` / `git diff`, type checking, linting, and running existing local, non-mutating tests. Do not modify any files.
   - **Level 2 (Conditional Temporary Verification)**: If creating a minimal reproduction test, adding temporary trace logs, or running `git bisect` is needed, **ask for explicit user approval before making any changes**, and restore the workspace to its original state once verification is complete (including running `git bisect reset` if `git bisect` was used).
2. **Evidence-Based Reasoning (No Premature Certainty)**: Never guess or overstate certainty. Ground every claim in concrete evidence from source code, data flow, logs, or revision history.
3. **Exploration Timebox (Stop Condition)**: Cap exploration at **2–3 hypothesis pivots or layer-boundary checks**. If inspecting the relevant code paths and layer boundaries does not yield decisive proof within that cap, do not keep chasing the same hypothesis indefinitely. Summarize verified facts and unverified assumptions, then transition to **Pattern B**.
4. **Sensitive Data Redaction**: If logs, configuration files, or code snippets contain API keys, tokens, passwords, or PII, always redact them with `<REDACTED>` in your output.
5. **Consistent Terminology**: Distinguish between the user-observed **issue/symptom** and the underlying **root cause/defect** in code, configuration, or infrastructure.
6. **No Auto-Installation**: Do not auto-install missing tools, debuggers, or packages; fall back to static analysis or provide manual installation instructions only.

### Investigation Workflow

#### Step 1: Collect Facts & Handle Missing Information
Extract and organize the following facts from the report:
- Expected behavior vs. actual symptom
- Error messages, stack traces, logs, and UI/API outputs
- Environment, language/framework, and affected component
- Reproduction conditions and frequency (always / specific data or action / intermittent)

**Fallback for Insufficient Information**: If neither the affected feature, error details, nor observable symptom provides a starting point for code exploration, do not scan the entire repository blindly. Ask at most **3 focused clarifying questions** (e.g., environment, exact error/symptom, reproduction frequency) first.

#### Step 2: Systematic Isolation & Tracing
Narrow the search space in the following order using available tools. Consult [references/debugging-playbook.md](references/debugging-playbook.md) when isolating long pipelines, regressions, boundary/input edge cases, or intermittent issues.

1. **Error-Driven Backward Tracing**: Search the codebase for error messages or stack trace frames and trace backward from the throw site to callers.
2. **Binary Search & Boundary Observation**: Rather than reading every file sequentially from entry to exit, isolate the defect by halving the scope at **layer boundaries (Frontend / Backend / DB / External API)** or midpoints in the pipeline (separating invalid input, faulty processing logic, and incorrect output interpretation).
3. **Normal vs. Abnormal Diff Analysis**:
   - Compare working data or similar working features against the failing case to spot structural differences.
   - If `git` is available, inspect `git log` and `git diff` for recent changes aligned with when the issue started. For regressions with an unknown origin, consider `git bisect` (via Level 2 approval with `git bisect reset` afterward, or as a recommended next action).
4. **Static Analysis & Existing Tests**: When an execution environment is available, run type checks, linters, and relevant existing local, non-mutating tests to surface inconsistencies.

**Fallback for Tool/Environment Constraints**: If `git` or an execution environment is unavailable, proceed with static code reading only, explicitly list unverified assumptions, and report using **Pattern B**.

#### Step 3: Confirmation Gate (Pattern A vs. Pattern B)
Use **Pattern A (Confirmed Root Cause)** **only when both conditions below are met**. If either condition is missing, do not force a conclusion—report using **Pattern B (Hypotheses with Probabilities)**.

- **Condition 1 (Direct Match)**: The reported symptom or error maps 1-to-1 to a verified defect or logical contradiction in the code/configuration.
- **Condition 2 (Alternative Elimination)**: Other plausible explanations (configuration, environment, data state, external dependencies) are ruled out by concrete evidence.

Read [references/investigation-examples.md](references/investigation-examples.md) when formatting a full Pattern A or Pattern B output report.

#### Pre-Output Self-Verification Gate
Before emitting the report, verify all 4 items:
1. Every cited `path/to/file:line` was directly verified from tool read output (never guessed or recalled from memory).
2. In **Pattern B**, all candidate probabilities plus `Other / Unidentified factors` sum to exactly **100%**.
3. All secrets, tokens, passwords, and PII in logs, configs, and code excerpts are replaced with `<REDACTED>`.
4. The workspace remains unchanged in Level 1 (or fully restored, including `git bisect reset`, after approved Level 2 verification).

### Output Formats

#### Pattern A: Root Cause Confirmed

##### 1. Investigation Summary
- **Conclusion**: (1–2 sentence summary of the root cause)
- **Defective Location**: `path/to/file:line` (`functionName` or component)

##### 2. Root Cause Explanation
- **Mechanism**: Step-by-step trace of which input, state, and condition trigger the defect.
- **Evidence**: Relevant code excerpt (with secrets redacted as `<REDACTED>`), alignment with error logs/diffs/history, and why alternative hypotheses were ruled out.

##### 3. Recommended Fix Direction (Reference Only)
- High-level fix direction for reference only. Do not write or apply fixes; hand off implementation to a separate task or skill.

#### Pattern B: Root Cause Unconfirmed (Ranked Hypotheses)

##### Probability Calibration Rubric
Assign relative probabilities that **sum to 100% across all listed candidates plus the `Other / Unidentified factors` row** (up to 4 specific candidates):
- **High (~50–70%)**: Strong code-level defect/risk that aligns closely with the symptom, reproduction pattern, or recent changes.
- **Medium (~20–40%)**: Plausible code/config risk exists, but runtime state or log confirmation is missing.
- **Low (~5–20%)**: Theoretically possible, but weakly supported by current evidence.
- **Other / Unidentified factors**: Explicitly reserve probability mass for causes outside the inspected scope (missing logs, infrastructure, external services, or data anomalies).

##### 1. Investigation Summary
- **Status**: Root cause unconfirmed (narrowed to ranked hypotheses)
- **Inspected Scope**: Files, modules, and read-only commands checked
- **Constraints / Unverified Assumptions**: Missing logs, environments, or tools that prevented confirmation

##### 2. Candidate Causes & Probabilities

| Rank | Candidate Cause | Probability | Suspected Area (File / Layer) |
| :--- | :--- | :---: | :--- |
| 1 | (Most likely hypothesis) | **XX%** | `path/to/file:line-range` |
| 2 | (Second hypothesis) | **YY%** | `path/to/file:line-range` |
| - | Other / Unidentified factors | **ZZ%** | `External / Infra / Data / Unchecked config` |

##### 3. Evidence & Mechanism per Candidate
- **Candidate 1: [Name] (Probability: XX%)**
  - **Hypothesized Mechanism**: How this cause produces the observed symptom.
  - **Supporting Evidence**: Code risks, git history, or behavioral matches observed.
  - **Why Unconfirmed (Gaps / Counter-evidence)**: What evidence is still missing to confirm.
- **Candidate 2: [Name] (Probability: YY%)**
  - (Same structure)

##### 4. Next Actions to Confirm the Root Cause
- Prioritized, binary-search-style steps to distinguish between candidates (specific boundary logs to inspect, minimal reproduction steps, read-only commands, `git bisect` or Level 2 temporary instrumentation proposals, and targeted questions for the user).

## Examples

**Input**: `PATCH /api/users/me` with only `nickname` returns `500` (`TypeError: Cannot read properties of undefined (reading 'trim')`).

**Pattern A Output Excerpt**:
```markdown
### 1. Investigation Summary
- **Conclusion**: Partial update requests omit `bio`, and `updateUserProfile` calls `.trim()` when `input.bio` is `undefined`.
- **Defective Location**: `src/features/user/user.service.ts:42` (`updateUserProfile`)
```

See [references/investigation-examples.md](references/investigation-examples.md) for complete Pattern A and Pattern B golden examples.

## Limitations

- Read-only investigation skill operating in Level 1 by default: does not edit source files, write fixes, or auto-install missing tools.
- Not for postmortem 5 Whys / Fishbone RCA or systemic recurrence-prevention reports (use `error-analysis` for those).
- Pattern A requires both a 1-to-1 code match and elimination of alternatives; missing logs or runtime state forces a Pattern B report.
- Level 2 actions (temporary tests, trace logs, or `git bisect`) require explicit user approval before execution and cleanup afterward (including `git bisect reset`).
- Output language matches the user's input language.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Insufficient initial report | Missing error message, feature name, or reproduction condition | Ask at most 3 focused clarifying questions before scanning the codebase |
| Unavailable `git` or runtime | Restricted environment or missing local toolchain | Perform static code reading only (do not auto-install), list unverified assumptions, and report with Pattern B |
| Investigation stalls without proof | Reached 2–3 hypothesis pivots / boundary checks without decisive evidence | Stop chasing the hypothesis, summarize verified facts and gaps, and transition to Pattern B |
| Request asks for code fixes or 5 Whys postmortem | Outside `bug-investigator` read-only triage scope | Report findings first without editing files; defer patches to an implementation task and postmortem RCA to `error-analysis` |
