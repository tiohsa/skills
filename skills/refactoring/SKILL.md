---
name: refactoring
description: Use for code improvement and legacy code work to guide incremental refactoring and code smell removal without changing behavior. Do not use for feature additions or behavior-changing bug fixes.
metadata:
  author: "agent-skills-installer"
  version: "1.0.0"
  tags:
    - refactoring
    - code-smells
    - legacy-code
    - maintainability
---

# Refactoring

## Purpose

Provide techniques for improving internal code structure without changing externally visible behavior, based on Martin Fowler's Refactoring.

## Prerequisites

- Read access to the target code and its callers.
- An automated test suite or reproducible input/output checks to verify behavior preservation, plus any project-configured static or build checks (`typecheck`, `lint`, `build`).

## Refactoring Principles

### Basic Rules

1. **Proceed in small steps** - Do not make large changes all at once
2. **Keep tests and checks passing** - Tests and configured static/build checks should pass before and after refactoring
3. **Do not change behavior** - Externally visible behavior stays the same, including edge cases and output formatting
4. **One change at a time** - Do not mix multiple changes

### When to Refactor

- Clean up existing code before adding a feature
- Improve the structure that caused a bug while fixing it (keep the structural refactoring and the behavior-changing bug fix in separate steps)
- Address issues found during code review
- When understanding the code takes too long

---

## Code Smells

Signals that refactoring may be needed. See [code-smells.md](references/code-smells.md) for details.

| Smell | Symptom | Common Treatment |
|--------|------|----------|
| **Long Method** | Function is too long | Extract Function |
| **Large Class** | Class has too many responsibilities | Extract Class |
| **Duplicate Code** | Code is duplicated | Extract Function |
| **Long Parameter List** | Too many parameters | Introduce Parameter Object |
| **Feature Envy** | Depends heavily on another class's data | Move Function |
| **Data Clumps** | Data that is used together repeatedly | Extract Class |
| **Primitive Obsession** | Overuse of primitive types | Replace Primitive with Object |
| **Switch Statements** | Repeated branching | Decompose Conditional, Replace Conditional with Lookup Table, or Replace Conditional with Polymorphism |

---

## Key Refactoring Techniques

Select the smallest technique that addresses the code smell; see the reference guides for Before/After examples and step-by-step mechanics.

| Technique | When to Use | Reference |
| :--- | :--- | :--- |
| **Extract Function** | Split a long or multi-responsibility function | [composing-methods.md](references/composing-methods.md) |
| **Move Function** | Relocate a function to the class or module whose data it uses most | [moving-features.md](references/moving-features.md) |
| **Replace Conditional with Lookup Table** | Each branch selects a simple value or function and polymorphism would add unnecessary structure | [simplifying-conditionals.md](references/simplifying-conditionals.md) |
| **Replace Conditional with Polymorphism** | Multi-branch type switching with distinct behavior across multiple call sites | [simplifying-conditionals.md](references/simplifying-conditionals.md) |
| **Replace Primitive with Object** | Primitive values carry domain validation or formatting rules | [organizing-data.md](references/organizing-data.md) |

---

## Guardrails

- **Preserve Public Contracts**: Do not change exported function signatures, public types/classes, error types, endpoints, CLI arguments, log formats, or serialized schemas unless explicitly requested.
- **Keep Diffs Focused**: Do not mix formatting-only changes, unrelated cleanups, feature work, or bug fixes into a refactoring step.
- **Avoid Premature Abstraction**: Do not introduce new classes, layers, or helpers for one-off logic unless it clearly improves readability or eliminates real duplication. Prefer lookup tables or guard clauses over polymorphism when branch differences are simple.
- **Stop & Escalate**: Stop and ask the user if tests are missing for high-risk logic whose behavior cannot be safely inferred, the same step fails twice, or the change requires modifying public interfaces.

---

## Instructions

### 1. Run Baseline Verification

Inspect the target code's callers and public boundaries (exports and external references) before making edits.

```bash
# Confirm that tests and any project-configured static/build checks pass before editing
# Examples: pytest tests/, npm test, pnpm test, bundle exec rspec
<project-test-command>
# If configured: typecheck / lint / build
<project-typecheck-lint-build-commands>
```

If tests are missing, capture current behavior with narrow characterization tests or input/output examples before changing code. If you add characterization tests, verify they pass before starting refactoring (keep test additions and structural edits in separate steps).

### 2. Apply a Small Change

Apply only one structural refactoring step at a time within the requested scope.

### 3. Re-run Verification

```bash
<project-test-command>
# If configured: typecheck / lint / build
<project-typecheck-lint-build-commands>
```

Compare representative boundary cases before and after the change, especially empty collections, default branches, rounding, ordering, whitespace, and serialized output. If any test, typecheck, lint, or build check fails, revert the last step immediately and isolate the cause before continuing.

### 4. Commit Only When Requested

Do not commit automatically. If the user asked for a commit, make one focused commit after all checks pass.

### 5. Repeat Until Done — or Stop & Escalate

- **Done**: Stop when the requested target (or in-scope code smell) is resolved and all configured checks (tests, typecheck, lint, build) pass. Leave unrelated code untouched.
- **Stop / Escalate**: Stop and ask the user if any condition in `Guardrails > Stop & Escalate` is met.

---

## Examples

### Incremental Step-by-Step Refactoring

```bash
# 1. Confirm baseline tests and static/build checks pass before editing
pytest tests/test_invoice.py
# If configured in the project: mypy src/ && ruff check src/

# 2. Apply a single small refactoring (e.g., Extract Function on print_invoice)

# 3. Re-run tests, static/build checks, and boundary cases (empty items, zero tax, rounding)
pytest tests/test_invoice.py
# If configured in the project: mypy src/ && ruff check src/
```

---

## References

- **Code Smells**: [code-smells.md](references/code-smells.md)
- **Composing Methods**: [composing-methods.md](references/composing-methods.md)
- **Moving Features**: [moving-features.md](references/moving-features.md)
- **Organizing Data**: [organizing-data.md](references/organizing-data.md)
- **Simplifying Conditionals**: [simplifying-conditionals.md](references/simplifying-conditionals.md)

## Limitations

- Guide-only skill: does not replace language-specific static analyzers or compiler checks.
- Safe refactoring depends on test coverage; without tests, only small, easily verifiable structural steps should be attempted.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Tests fail after a step | Behavior changed unintentionally or hidden dependency broke | Revert the step, inspect boundary inputs/side effects, and re-apply in smaller increments |
| No existing tests | Legacy module lacks test harness | Add narrow characterization tests capturing current inputs/outputs before editing |
| Same step fails twice or public API is affected | Hidden coupling, unclear legacy behavior, or breaking-change boundary reached | Revert the step, stop refactoring, and report the constraint and options to the user |
