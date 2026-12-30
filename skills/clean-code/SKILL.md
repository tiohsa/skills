---
name: clean-code
description: Use when implementing new code or feature changes, or running a read-only pre-change self-review. Do not use for refactoring or merge-gate reviews.
metadata:
  author: "skills-maintainers"
  tags:
    - clean-code
    - implementation
    - code-quality
    - self-review
---

# Clean Code

## Purpose

Write readable, maintainable code for new implementations and feature changes, and perform read-only pre-change self-reviews so changes remain clear, minimal, and safe to modify.

## Prerequisites

- Read access to target source files or `git diff`, plus the repository's `AGENTS.md` (if present) and linter/formatter configurations.
- Access to the project's test runner, linter, and type checker when configured and applying code changes.

## When to Use

- Designing new modules, splitting functions, or implementing requested feature changes with clear intent, naming, control flow, and error handling
- Performing a read-only clean-code self-review on code or a `git diff` before committing or requesting a review

### When NOT to Use (Out of Scope)

- Emergency hotfixes or throwaway spikes where structural cleanup would add unnecessary risk
- Behavior-preserving refactoring, code-smell cleanup, or incremental Seam introduction in existing/legacy code (use the `refactoring` skill instead)
- Full Red-Green-Refactor test-driven development cycles
- Structured code reviews that include a merge-gate decision across an entire diff

## Reference

For detailed techniques and the "Detection Sign → Fix Action" appendix checklist, see [references/clean-code-techniques.md](references/clean-code-techniques.md) (read the relevant `§1`–`§8` section during Step 2 and the appendix checklist during Step 3).

## Core Philosophy

When in doubt, follow this priority order:

1. **Repository Reality First**: Prioritize the target repository's `AGENTS.md` (if present), Linter/Formatter configurations, and established language/project idioms over the heuristics in this skill.
2. **Readability Above All**: Write code that not only works correctly, but also allows others to understand its intent and modify it safely.
3. **Kent Beck's Four Rules of Simple Design**: Passes all tests, eliminates duplication of knowledge within the same responsibility/reason to change (avoid merging coincidental structural similarities), expresses design intent, and minimizes the number of elements.
4. **Scoped Cleanliness**: Keep readability improvements strictly within the code you are authoring or modifying for the current task; do not expand into standalone refactoring of unrelated existing code (defer that to the `refactoring` skill in a separate step).
5. **Non-Dogmatic Principle (No Over-Engineering)**: Do not apply principles or patterns dogmatically. Abstract only after the same type-branching or reason-to-change duplication appears in multiple places, and do not preemptively create single-implementation interfaces with no planned swap.

## Guardrails

- **Redact Secrets & PII**: Never echo, log, or embed exposed secrets, credentials, tokens, or personal data (PII) in code, examples, or review reports; replace exposed values with `<REDACTED>`.
- **No Auto-Installation**: Never automatically install missing tools, linters, formatters, type checkers, or packages; report what is missing and proceed with manual/available checks or ask the user.
- **Bounded Retries**: Stop after at most 2 failed lint, type-check, or test repair attempts on the same issue, report the failure details, and escalate to the user instead of looping.
- **File-Write Boundary**: In Implementation Mode, edit only files directly required for the requested scope. In Self-Review Mode, do not modify any files (strictly read-only).
- **Output Language**: Match the user's input language in reports and explanations while keeping code identifiers and repository conventions unchanged.

## Instructions

### Step 1: Determine Mode, Check Preconditions, and Identify Verification Means

Determine the working mode from the request, and check the target repository's `AGENTS.md` (if present), conventions, and build/lint/formatter/test commands.

- **Implementation Mode**: Write new modules/functions or implement requested changes following the project's naming, idioms, and layer conventions while separating responsibilities. Edit files strictly within the requested scope.
- **Self-Review Mode**: Read the target code or diff and propose concrete fixes based on the detection signs in [references/clean-code-techniques.md](references/clean-code-techniques.md) (read-only; do not modify files).
- **Order for Mixed Requests**: When asked to refactor existing code and add features at the same time, keep them separate—run the `refactoring` skill first while existing tests pass, then apply `clean-code` for the new implementation in a separate step or commit.
- **Fallback for Missing or Ambiguous Input**: If target files or a `git diff` are not provided (and no local diff exists), ask the user to specify the target scope instead of guessing or scanning unrelated files. If it is unclear whether edits are requested, default to read-only Self-Review Mode or ask for confirmation before modifying files.

### Step 2: Apply Clean Code by Area

Depending on the issues in the target code, refer to the relevant section in [references/clean-code-techniques.md](references/clean-code-techniques.md). Treat numeric guidelines and language constructs not as absolute rules, but as detection signs (smell indicators) adapted to the target language's idioms.

- `§1` Naming / `§2` Functions / `§3` Conditionals & Control Flow / `§4` Error Handling & Null Safety
- `§5` Data, Constants & Types / `§6` Classes & OO Design / `§7` Coupling & Boundaries / `§8` Layout, Formatting & Comments

### Step 3: Self-Review Gate

Before finalizing changes or proposals, audit the following:

- Delegate mechanical checks—formatting, unused code, types, lint—to the project's automated tools (Formatter / Linter / Type Checker) and ensure they pass.
- Self-audit semantic aspects—design intent, naming, separation of responsibilities, over-engineering—against all items in the "Appendix: Self-Review Checklist" in [references/clean-code-techniques.md](references/clean-code-techniques.md) (conditionals, negative conditions, nesting, functions, constants, SRP/OCP/LSP/ISP/DIP, over-engineering, noise).

### Step 4: Verify and Report

- **With Code Changes**: Run the repository's defined build, lint, type-check, and scoped test commands and confirm they pass (if running the full test suite is impractical or environment-dependent, state the executed scope; if no test harness exists, state the required verification steps). Stop after at most 2 failed repair attempts on the same lint/test failure and escalate. Concisely report the intent of the changes (Why), the main principles applied, verification results, and any remaining risks or future refactoring candidates.
- **Self-Review Mode (No Changes)**: Build/test execution is not required; report findings using the template below (replace any exposed secrets or PII with `<REDACTED>`). If no issues are found within scope, state `No clean-code issues found within scope.` instead of an empty table.

```markdown
| Location | Detection Sign | Priority | Concrete Fix |
| --- | --- | --- | --- |
| `path/to/file.ext:line` | <smell or detection sign> | High / Medium / Low | <specific minimal fix> |
```

## Examples

### Flatten Deep Nesting with Guard Clauses

Before:

```ts
function processOrder(order: Order | null): Result {
  if (order) {
    if (order.items.length > 0) {
      if (order.isPaid) {
        return ship(order);
      }
    }
  }
  return { ok: false, reason: "invalid" };
}
```

After:

```ts
function processOrder(order: Order | null): Result {
  if (!order || order.items.length === 0 || !order.isPaid) {
    return { ok: false, reason: "invalid" };
  }
  return ship(order);
}
```

### Self-Review Mode Output (Read-Only)

| Location | Detection Sign | Priority | Concrete Fix |
| --- | --- | --- | --- |
| `src/orders/process.ts:14` | `if` nested 3 levels deep | Medium | Flatten with guard clauses for `!order`, empty items, and unpaid state |
| `src/orders/process.ts:42` | Hardcoded status literal `status === 2` | Low | Replace with `OrderStatus.Shipped` constant/enum |

## Gotchas

- **Never Mix Spec Changes and Structural Cleanup**: Do not add features and refactor in the same change step; separate them into distinct steps or commits so all tests pass at every stage.
- **Never Break Protected Files or Public Contracts**: Do not edit generated files, migrations, lockfiles, or vendored code. Require an explicit request or user confirmation—and verify all repository references first—before renaming, changing signatures of, or deleting public APIs, serialization contracts, or dynamically referenced symbols.
- **Never Silently Disable Safeguards**: Do not bypass compiler warnings, lint rules, or failing tests by commenting them out or adding suppression directives. If a third-party constraint or false positive cannot be resolved within scope, do not suppress it silently—explicitly state the reason and report/escalate to the user.

## Limitations

- Heuristics defer to the target repository's `AGENTS.md` (if present), linter/formatter rules, and established idioms.
- Not intended for emergency hotfixes, behavior-preserving refactoring or legacy Seam introduction (use `refactoring`), full TDD cycles, or structured merge-gate reviews.
- Self-Review Mode is strictly read-only and does not edit files.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| --- | --- | --- |
| Request asks to refactor existing code without behavior changes | Behavior-preserving restructuring belongs to the `refactoring` skill | Defer to `refactoring` (or run `refactoring` first and `clean-code` in a separate implementation step) |
| Request mixes new features and refactoring | Spec changes and structural cleanup combined in one step | Separate structural cleanup (`refactoring`) and feature implementation (`clean-code`) into distinct steps or commits |
| Linter rule conflicts with a clean-code heuristic | Project linter or third-party constraint enforces a different pattern | Follow the repository linter/config; escalate rather than suppressing rules |
| Lint or test repair fails twice | Root cause is outside task scope or requires design clarification | Stop retrying after 2 attempts, preserve safeguards, and escalate with failure details |
