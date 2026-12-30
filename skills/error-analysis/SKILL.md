---
name: error-analysis
description: Use when running postmortem root cause analysis (5 Whys, Fishbone) and recurrence prevention for failures. Do not use for live bug triage or fixes.
metadata:
  author: "skills-maintainers"
  tags:
    - root-cause-analysis
    - postmortem
    - five-whys
    - recurrence-prevention
---

# Postmortem Root Cause Analysis (error-analysis)

## Purpose

Conduct blameless postmortem and incident root cause analysis (RCA) for known failures using **5 Whys**, **4M Fishbone Diagrams**, and the **Iceberg Model**, then design systemic recurrence-prevention countermeasures across a 5-tier hierarchy. Match the output language to the user's input language.

## Prerequisites

- A failure summary, incident timeline, error messages/logs, or confirmed defect from prior triage (for example, output from `bug-investigator`).
- Read-only context about the affected system, workflow, or operational controls.

## Instructions

Analyze provided incident facts systematically to uncover structural causes rather than symptoms or individual blame.

### Scope & Guardrails (Strict)

1. **Read-Only / Chat-Only Default**: This is a guide-only RCA skill. Do not edit source files, apply patches, change configuration, or run mutating commands. Defer live code-level bug triage and stack-trace hunting to `bug-investigator`, and defer code fixes to a separate implementation task.
2. **Blameless & Evidence-Based**: Attribute causes to system, design, or process gaps—never to individuals. Separate confirmed facts from assumptions.
3. **Sensitive Data Redaction**: Always replace secrets, API keys, tokens, passwords, and PII—including raw user IDs and sensitive variable or state values in error logs—with `<REDACTED>`.
4. **No Auto-Installation**: Do not auto-install missing tools, log analyzers, or packages; provide manual instructions only if needed.
5. **Bounded Questions & Analysis Depth**:
   - If core facts (what failed, impact, timeline/context) are missing, ask at most **3 focused clarifying questions** before proceeding.
   - Cap **5 Whys** at **5–7 iterations**; stop as soon as an actionable systemic root cause is reached or observable evidence is exhausted (mark remaining gaps as unverified instead of speculating).
6. **Output Language Boundary**: Write the RCA report in the same language as the user's input.

### Workflow

1. **Establish Facts & Classify the Failure**:
   - Summarize impact, timeline, affected layer, and confirmed vs. unverified details (with sensitive values replaced by `<REDACTED>`).
   - Classify the failure using the Error Taxonomy below.
2. **Select the Analysis Method**:
   - **Single linear failure chain with a clear trigger** -> **5 Whys** (stop at 5–7 whys or when evidence is exhausted).
   - **Multi-factor or ambiguous incident (infra, data, process, people)** -> **4M Fishbone Diagram** (`Machine`, `Material`, `Method`, `Man`) to map contributing branches, then apply **5 Whys** to the primary confirmed branch.
   - **Recurring incident pattern or systemic outage** -> **Iceberg Model** (`Events` -> `Patterns` -> `Structures`) to move from reactive symptoms to structural drivers.
3. **Design Recurrence-Prevention Countermeasures (5-Tier Hierarchy)**:
   Rank proposed actions from strongest to weakest:
   1. **Eliminate**: Remove the failure mode entirely or automate away manual steps.
   2. **Prevent**: Add guardrails (types, linting, input validation, automated tests, CI checks).
   3. **Detect**: Improve observability (alerts, monitoring, redacted structured logging).
   4. **Mitigate**: Limit blast radius (timeouts, retries, circuit breakers, rollbacks).
   5. **Procedural**: Runbooks or checklists (use only as a supplement, never as the sole permanent fix).
4. **Pre-Output Self-Verification**:
   - Every causal link cites provided evidence (speculative leaps removed or marked unverified).
   - Secrets, tokens, passwords, raw user IDs, and sensitive variables are replaced with `<REDACTED>`.
   - Zero blaming language; permanent fixes target systemic controls, not "be more careful."
   - No files were modified.

### Error Taxonomy

| Category | Characteristics | Common Causes | Postmortem Prevention Focus |
| :--- | :--- | :--- | :--- |
| **Syntax error** | Caught before execution/build | Missing delimiters, typos, invalid indentation | Formatting, linting, pre-commit and CI checks |
| **Runtime error** | Halts execution under specific states | Null/undefined access, type mismatches, unhandled exceptions | Strict validation, explicit error handling (never swallow exceptions), boundary tests |
| **Logic error** | Completes without crashing, wrong output | Off-by-one loops, operator precedence, misread specs | Unit/property tests, invariant checks, contract reviews |
| **Resource error** | Fails due to exhausted capacity or time | Memory leaks/OOM, pool/FD exhaustion, unbounded recursion, timeouts | Resource lifecycle cleanup, pagination/limits, timeouts, load testing |
| **Config / Process / Other** | Non-code deployment, infra, configuration, or workflow failure | `.gitignore`/lockfile omissions, misconfigured env vars, missing CI/review gates | Config validation, schema checks, CI gates, automation |

### RCA Report Output Template

```markdown
### 1. Incident Summary
- **Failure & Impact**: (What broke, duration, affected scope)
- **Error Category**: Syntax / Runtime / Logic / Resource / Config / Process / Other
- **Confirmed Facts**: (Evidence from timeline/logs; secrets and PII as `<REDACTED>`)
- **Unverified Gaps**: (Missing logs, metrics, or facts)

### 2. Root Cause Analysis
- **Method Selected**: 5 Whys / 4M Fishbone / Iceberg Model (and why)
- **Causal Chain**: (Step-by-step blameless breakdown stopping when systemic cause is reached or evidence runs out)
- **Root Cause Statement**: (1-2 sentences describing the actionable systemic gap)

### 3. Recurrence Prevention Plan
| Action | Tier (`Eliminate` / `Prevent` / `Detect` / `Mitigate` / `Procedural`) | Target Layer / Owner | Verification Criterion |
| :--- | :--- | :--- | :--- |
| (Proposed action) | Prevent | CI / Backend | (Observable check confirming guardrail works) |

### 4. Open Questions / Missing Evidence
- (Items needed to validate unverified branches, if any)
```

### References

- [references/root-cause-analysis.md](references/root-cause-analysis.md) — Read when running 5 Whys (including the evidence-exhaustion stop rule), drafting a 4M Fishbone Diagram, applying the Iceberg Model, or mapping countermeasures to the 5-tier recurrence-prevention hierarchy.
- [references/error-types.md](references/error-types.md) — Read when classifying failures across syntax, runtime, logic, and resource errors and selecting structural prevention patterns (including avoiding exception swallowing).
- [references/debugging-techniques.md](references/debugging-techniques.md) — Read only when interpreting supporting stack traces, log snippets, or historical regression context attached to a postmortem (use `bug-investigator` for active repository triage).

## Examples

**Input**: "Yesterday's batch job crashed with OOM after loading all records for user `<REDACTED>`. Run a postmortem RCA and propose prevention measures."

```markdown
### 1. Incident Summary
- **Failure & Impact**: Nightly batch export terminated with OOM after 12 minutes, delaying downstream reports.
- **Error Category**: Resource error
- **Confirmed Facts**: Heap usage spiked during record aggregation for account `<REDACTED>`; logs show an unbounded query fetching all historical rows into memory.
- **Unverified Gaps**: Exact row count threshold that triggered the container memory limit.

### 2. Root Cause Analysis
- **Method Selected**: 5 Whys (single linear failure chain with clear trigger)
- **Causal Chain**:
  1. Why? The worker exceeded its memory limit (OOM).
  2. Why? All historical records were materialized in an in-memory array before export.
  3. Why? The query lacked pagination or streaming cursors.
  4. Why? Initial implementation assumed small dataset sizes and lacked scale guardrails.
  5. Why? Automated tests and review checklists did not test or enforce bounded query size for batch jobs. (Root cause; stopped at 5 whys.)
- **Root Cause Statement**: Batch export lacked bounded pagination and CI/review guardrails for data-growth limits.

### 3. Recurrence Prevention Plan
| Action | Tier | Target Layer / Owner | Verification Criterion |
| :--- | :--- | :--- | :--- |
| Stream records in fixed-size pages | Eliminate | Batch service | Memory stays flat on 10x synthetic dataset test |
| Add static/lint rule or test requiring explicit `LIMIT`/pagination on batch queries | Prevent | CI / Test suite | Unbounded export test fails CI |
| Alert when batch heap exceeds 75% of limit | Detect | Monitoring | Synthetic spike triggers warning alert |
| Document batch memory sizing in runbook | Procedural | Ops docs | Runbook updated with sizing formula |

### 4. Open Questions / Missing Evidence
- What was the container memory limit and exact row count at OOM time?
- Do any other batch jobs share the same unbounded query pattern?
```

## Limitations

- Read-only / chat-only guide skill: does not edit source files, apply patches, execute tests, attach debuggers, collect live logs, or auto-install tools.
- Not intended for live code-level bug triage, stack-trace hunting, or writing fixes (use `bug-investigator` for read-only triage and an implementation task for fixes).
- Cannot confirm root causes beyond supplied evidence; stops and records gaps whenever facts are exhausted.
- Output language matches the user's input language.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Missing incident timeline, logs, or impact | Underspecified failure report | Ask at most 3 focused clarifying questions; avoid speculating past available facts |
| 5 Whys hits individual blame or guesswork | Missing systemic framing or exhausted evidence | Reframe around missing guardrails/processes, or stop and list open evidence gaps |
| Multiple tangled causes in one outage | Linear 5 Whys is too narrow | Map branches with a 4M Fishbone Diagram or Iceberg Model first, then run 5 Whys on the top confirmed branch |
| Request asks to edit code or debug a live repo | Outside postmortem RCA scope | Stay read-only; defer live code triage to `bug-investigator` and code patches to an implementation task |
