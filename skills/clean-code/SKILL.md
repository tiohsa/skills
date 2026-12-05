---
name: clean-code
description: "Use when writing clean code, resolving code smells, or running a pre-change self-review. Improves naming, functions, conditionals, and error handling. 日本語: クリーンコード実装・改善・セルフレビュー。"
metadata:
  author: "custom"
  tags:
    - clean-code
    - refactoring
    - code-quality
    - self-review
---

# Clean Code

## Purpose

Write readable, maintainable code, resolve code smells, and perform pre-change self-reviews so changes remain clear, minimal, and safe to modify.

## Prerequisites

- Read access to target source files or `git diff`, plus the repository's `AGENTS.md` and linter/formatter configurations.
- Access to the project's test runner, linter, and type checker when applying code changes.

## When to Use

- Designing new modules or splitting functions to write code with clear intent that can be changed safely
- Resolving code smells such as bloated functions/classes, deep nesting, duplicated logic, or poor naming/error handling
- Performing a clean-code self-review before committing or reviewing changes

### When NOT to Use (Out of Scope)

- Emergency hotfixes or throwaway spikes where structural cleanup would add unnecessary risk
- Large-scale refactoring or incremental Seam introduction in hard-to-test legacy code
- Full Red-Green-Refactor test-driven development cycles
- Structured code reviews that include a merge-gate decision across an entire diff

## Reference

For detailed techniques and the "Detection Sign → Fix Action" appendix checklist, see [references/clean-code-techniques.md](references/clean-code-techniques.md).

## Core Philosophy

When in doubt, follow this priority order:

1. **Repository Reality First**: Prioritize the target repository's `AGENTS.md`, Linter/Formatter configurations, and established language/project idioms over the heuristics in this skill.
2. **Readability Above All**: Write code that not only works correctly, but also allows others to understand its intent and modify it safely.
3. **Kent Beck's Four Rules of Simple Design**: Passes all tests, eliminates duplication of knowledge within the same responsibility/reason to change (avoid merging coincidental structural similarities), expresses design intent, and minimizes the number of elements.
4. **Boy Scout Rule**: When touching existing code, limit readability improvements to the area around your changes and avoid mixing in unrelated large-scale formatting beyond the review scope.
5. **Non-Dogmatic Principle (No Over-Engineering)**: Do not apply principles or patterns dogmatically. Abstract only after the same type-branching or reason-to-change duplication appears in multiple places, and do not preemptively create single-implementation interfaces with no planned swap.

## Instructions

### Step 1: Determine Mode, Check Preconditions, and Identify Verification Means

Determine the working mode from the request, and check the target repository's `AGENTS.md`, conventions, and build/lint/formatter/test commands.

- **New Implementation Mode**: Follow the existing project's naming, idioms, and layer conventions while separating responsibilities.
- **Refactoring Mode**: Assume no change to observable external behavior—including specs, tests, error contracts, concurrency, and performance characteristics—and verify that existing tests pass before making changes. If tests are insufficient and a test harness exists, add characterization tests within the task scope first. If no test harness exists or the code cannot be tested without structural changes, do not proceed; confirm the approach and verification plan with the user.
- **Self-Review Mode**: Read the target code or diff and propose concrete fixes based on the detection signs in [references/clean-code-techniques.md](references/clean-code-techniques.md) (do not modify files).
- **Order for Mixed Requests**: When asked to add features and refactor at the same time, either clean up first while existing tests pass, or separate the work into distinct steps/commits.

### Step 2: Apply Clean Code by Area

Depending on the issues in the target code, refer to the relevant section in [references/clean-code-techniques.md](references/clean-code-techniques.md). Treat numeric guidelines and language constructs not as absolute rules, but as detection signs (smell indicators) adapted to the target language's idioms.

- `§1` Naming / `§2` Functions / `§3` Conditionals & Control Flow / `§4` Error Handling & Null Safety
- `§5` Data, Constants & Types / `§6` Classes & OO Design / `§7` Coupling & Legacy Code / `§8` Layout, Formatting & Comments

### Step 3: Self-Review Gate

Before finalizing changes or proposals, audit the following:

- Delegate mechanical checks—formatting, unused code, types, lint—to the project's automated tools (Formatter / Linter / Type Checker) and ensure they pass.
- Self-audit semantic aspects—design intent, naming, separation of responsibilities, over-engineering—against all items in the "Appendix: Self-Review Checklist" in [references/clean-code-techniques.md](references/clean-code-techniques.md) (conditionals, negative conditions, nesting, functions, constants, SRP/OCP/LSP/ISP/DIP, over-engineering, noise).

### Step 4: Verify and Report

- **With Code Changes**: Run the repository's defined build, lint, type-check, and scoped test commands and confirm they pass (if running the full test suite is impractical or environment-dependent, state the executed scope; if no test harness exists, state the required verification steps). Concisely report the intent of the changes (Why), the main principles applied, and any remaining risks or future refactoring candidates.
- **Self-Review Mode (No Changes)**: Build/test execution is not required; concisely report the detection signs, locations, concrete fix proposals, and priorities.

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

## Gotchas

- **Never Mix Spec Changes and Structural Cleanup**: Do not add features and refactor in the same change step; separate them into distinct steps or commits so all tests pass at every stage.
- **Never Break Protected Files or Public Contracts**: Do not edit generated files, migrations, lockfiles, or vendored code. Do not rename, change signatures of, or delete public APIs, serialization contracts, or dynamically referenced symbols without checking references across the entire repository or receiving an explicit request.
- **Never Silently Disable Safeguards**: Do not bypass compiler warnings, lint rules, or failing tests by commenting them out or adding suppression directives. If a third-party constraint or false positive cannot be resolved within scope, do not suppress it silently—explicitly state the reason and report/escalate to the user.

## Limitations

- Heuristics defer to the target repository's `AGENTS.md`, linter/formatter rules, and established idioms.
- Not intended for emergency hotfixes, large-scale legacy refactoring requiring Seams, full TDD cycles, or structured merge-gate reviews.
- Refactoring mode requires existing passing tests or added characterization tests before editing.

## Troubleshooting

| Symptom | Cause | Solution |
| --- | --- | --- |
| No test harness exists for refactoring target | Legacy module lacks tests or cannot be tested without structural changes | Stop before editing and confirm the verification plan with the user |
| Request mixes new features and refactoring | Spec changes and structural cleanup combined in one step | Clean up first while tests pass, or separate into distinct steps/commits |
| Linter rule conflicts with a clean-code heuristic | Project linter or third-party constraint enforces a different pattern | Follow the repository linter/config; escalate rather than suppressing rules |
