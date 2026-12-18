---
name: spec-author
description: Use when drafting bounded SPEC.md task specifications with Acceptance Criteria before coding. Do NOT use for cross-service architecture design.
metadata:
  author: "agent-skills-installer"
  version: "2.1.0"
  tags:
    - spec
    - specification
    - acceptance-criteria
    - planning
---

# spec-author

## Purpose

Draft concise, verifiable `SPEC.md` documents for bounded single-PR coding tasks so implementation agents stay within explicit scope and downstream code reviews have deterministic pass/fail criteria. Settle cross-service architecture or design trade-offs upstream before authoring `SPEC.md`.

## Prerequisites

- A task description, bug report, or rough feature request with settled upstream cross-service architecture.
- Optional: workspace access to inspect existing interfaces, error formats, auth middleware, database schemas, and test suites.

## Instructions

### When to Use

- Defining `Goal`, `Non-goals / Out-of-scope`, `Acceptance Criteria`, and `Constraints` from a task description, bug report, or rough request before coding or implementation planning.
- Converting vague adjectives (such as "fast", "secure", or "intuitive") into observable inputs, outputs, status codes, or thresholds.
- Splitting an oversized request into bounded, reviewable specification units.

### Workflow

### Step 1: Capture Intent and Inspect Context

When a workspace exists, inspect relevant existing interfaces (routes, CLI flags, SDK signatures, event schemas), error formats, auth middleware, database schemas, and test suites before drafting. Tag any unverified repo convention or inferred default inline as `[ASSUMPTION: <default>]`.

Identify:
1. **Goal:** The user or system outcome to achieve.
2. **Boundary and Error Cases:** Invalid inputs, permissions, empty states, concurrency, and timeouts.
3. **Adjacent Changes to Exclude:** Modules, UI, or schema changes that belong out of scope.

In interactive mode, if high-blast-radius behavior is ambiguous (authorization, data deletion, or breaking contracts), ask at most **3** focused questions with proposed defaults. When the user requests an immediate draft, or in non-interactive or subagent runs, draft directly with inline `[ASSUMPTION: <default>]` tags.

### Step 2: Draft `SPEC.md` Using the 5-Section Template

Draft the content in the same language as the user's input while keeping these 5 top-level section headings in English as written (omit Sections 4 or 5—or write `None`—when inapplicable; adapt sub-bullets in Sections 3 and 4 to the interface type):

```markdown
# SPEC: <Task Name>

## 1. Goal
- <1-2 sentences stating the outcome to achieve>

## 2. Non-goals / Out-of-scope
- <Explicitly list features, files, or refactors excluded from this task>

## 3. Acceptance Criteria
- [ ] **Happy Path:** Given <precondition/input>, when <action>, then <single observable outcome>.
- [ ] **Error / Boundary Case:** Given <invalid input or edge condition>, when <action>, then <expected error handling or status>.
- [ ] **Backward Compatibility (include only if touching an existing contract):** Given <existing consumer or suite>, when <action>, then <unchanged signatures, schemas, status codes, or named regression suite passes>.

## 4. Public Interface / Data Contract
- <Specify HTTP endpoints, CLI flags/exit codes, SDK signatures, event schemas, or DB migrations; omit or write None if inapplicable>

## 5. Constraints
- **Security:** <Auth/authz, input validation, or secret/logging rules; write None if inapplicable>
- **Performance:** <Latency, payload, or concurrency bounds; write None if inapplicable>
```

Keep internal variable names and helper structures out of `SPEC.md` unless required by a public contract, so valid implementation choices are not unnecessarily rejected during review. Testable Acceptance Criteria serve as the verification contract; if a non-obvious existing regression suite must run, name it in a compatibility criterion.

### Step 3: Validate Specification Readiness

Before finalizing, verify every check:

- **Atomic and Verifiable:** Each Acceptance Criterion states **one atomic observable behavior** translatable into an automated test or deterministic check—no `X or Y` ambiguous branches and no internal SQL or code directives.
- **Bounded Scope:** At least one `Non-goals / Out-of-scope` item limits implementation scope.
- **Error and Security Coverage:** At least one negative or boundary Acceptance Criterion is present, and security-sensitive operations (auth, billing, data deletion, untrusted input handling) state explicit validation or authorization rules.
- **No Open Assumptions at Handoff:** Flag every `[ASSUMPTION: <default>]` item; all assumptions must be confirmed or removed before freezing and handoff.
- **Split Oversized Scope:** Split unrelated domains into separate independent specs. If a single-domain task exceeds **8** atomic Acceptance Criteria, draft Phase 1 now and list Phase 2 items in `Non-goals / Out-of-scope`.

### Step 4: Deliver and Prompt for Freeze

Output `SPEC.md` in chat without writing files to disk unless the user explicitly asks to save a file or provides a target path (if writing to disk, check whether the file already exists before overwriting).

Keep inline `[ASSUMPTION: ...]` tags in `SPEC.md` for context, and when any remain, list all unresolved `[ASSUMPTION: ...]` items as a bulleted summary at the end of the chat output.

To **freeze** `SPEC.md`, the user confirms any `[ASSUMPTION: ...]` items and locks requirements before implementation planning (or Plan mode) and downstream code review (e.g., `code-review-gate`). If planning reveals new constraints, update `SPEC.md` and re-confirm with the user before coding starts.

## Examples

- **Vague request → verifiable Acceptance Criterion:**
  - *Bad:* "Login should be fast and secure."
  - *Good:* "Given a valid email and incorrect password, when `POST /auth/login` is called, then the server returns HTTP `401` with `error: invalid_credentials` without logging the password."
- See [references/examples.md](references/examples.md) when full completed specs or additional Bad vs. Good conversions are needed.

## Limitations

- Guide-only skill scoped to bounded single-PR tasks; cross-service architecture or design trade-offs must be settled upstream.
- Single-domain tasks exceeding **8** atomic Acceptance Criteria must be split into Phase 1 and Phase 2 (`Non-goals / Out-of-scope`).

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Unverifiable Acceptance Criteria | Vague adjectives ("fast", "intuitive") or `X or Y` branches | Rewrite each criterion as one observable Given/When/Then outcome |
| Oversized specification (> 8 ACs) | Multiple domains or phases combined into one spec | Split unrelated domains or defer Phase 2 items to `Non-goals / Out-of-scope` |
| Open `[ASSUMPTION: ...]` at handoff | Unconfirmed repo conventions or defaults remain | Ask up to 3 focused questions or have the user confirm/remove assumptions before freeze |
