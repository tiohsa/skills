---
name: refactoring
description: Use when refactoring existing or legacy code to remove code smells without changing behavior. Do not use for new features, bug fixes, or reviews.
metadata:
  author: "skills-maintainers"
  tags:
    - refactoring
    - code-smells
    - legacy-code
    - maintainability
---

# Refactoring

## Purpose

Improve internal structure and remove code smells in existing or legacy code without changing externally visible behavior, based on Martin Fowler's Refactoring.

## Prerequisites

- Read access to the target code, its callers, and the repository's `AGENTS.md` (if present).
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

### When NOT to Use (Out of Scope)

- Writing new modules or implementing feature changes from scratch (use `clean-code` instead)
- Behavior-changing bug fixes (keep structural refactoring and bug fixes in separate steps)
- Read-only pre-change self-reviews without modifying files (use `clean-code` Self-Review Mode instead)
- Benchmark-driven runtime, SQL, or N+1 performance tuning (use `performance-optimizer` instead)

---

## Code Smells

Signals that refactoring may be needed. See [references/code-smells.md](references/code-smells.md) when identifying smells before choosing a technique.

| Smell | Symptom | Common Treatment |
| --- | --- | --- |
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
| **Extract Function** | Split a long or multi-responsibility function | [references/composing-methods.md](references/composing-methods.md) |
| **Move Function** | Relocate a function to the class or module whose data it uses most | [references/moving-features.md](references/moving-features.md) |
| **Replace Conditional with Lookup Table** | Each branch selects a simple value or function and polymorphism would add unnecessary structure | [references/simplifying-conditionals.md](references/simplifying-conditionals.md) |
| **Replace Conditional with Polymorphism** | Multi-branch type switching with distinct behavior across multiple call sites | [references/simplifying-conditionals.md](references/simplifying-conditionals.md) |
| **Replace Primitive with Object** | Primitive values carry domain validation or formatting rules | [references/organizing-data.md](references/organizing-data.md) |

---

## Guardrails

- **Preserve Public Contracts**: Do not change exported function signatures, public types/classes, error types, endpoints, CLI arguments, log formats, or serialized schemas unless explicitly requested.
- **Keep Diffs Focused & Bounded**: Edit only target files within the requested scope (plus narrow characterization tests in a separate step when needed). Do not mix formatting-only changes, unrelated cleanups, feature work, or bug fixes into a refactoring step.
- **Avoid Premature Abstraction**: Do not introduce new classes, layers, or helpers for one-off logic unless it clearly improves readability or eliminates real duplication. Prefer lookup tables or guard clauses over polymorphism when branch differences are simple.
- **Redact Secrets & PII**: Never echo, log, or embed exposed secrets, credentials, tokens, or personal data (PII) in code, tests, diffs, or reports; replace exposed values with `<REDACTED>`.
- **No Auto-Installation**: Never automatically install missing test runners, linters, type checkers, or packages; report what is missing and ask the user how to proceed.
- **Output Language**: Match the user's input language in reports and explanations while keeping code identifiers and repository conventions unchanged.
- **Language-Agnostic Examples**: Reference snippets use Python solely to illustrate language-agnostic refactoring mechanics; adapt idioms and type checks to the target language.
- **Stop & Escalate**: Stop and ask the user if tests are missing for high-risk logic whose behavior cannot be safely inferred, the same step fails twice (max 2 failed attempts), or the change requires modifying public interfaces.

---

## Instructions

### 1. Run Baseline Verification

Inspect the target code's callers, public boundaries (exports and external references), and repository `AGENTS.md` (if present) before making edits.

```bash
# Confirm that tests and any project-configured static/build checks pass before editing
# Examples: pytest tests/, npm test, pnpm test, bundle exec rspec
<project-test-command>
# If configured: typecheck / lint / build
<project-typecheck-lint-build-commands>
```

If tests are missing, capture current behavior with narrow characterization tests or reproducible input/output examples before changing code. If you add characterization tests, verify they pass before starting refactoring (keep test additions and structural edits in separate steps). If behavior cannot be safely inferred for high-risk logic, stop and ask the user.

### 2. Apply a Small Change

Apply only one structural refactoring step at a time within the requested scope.

### 3. Re-run Verification

```bash
<project-test-command>
# If configured: typecheck / lint / build
<project-typecheck-lint-build-commands>
```

Compare representative boundary cases before and after the change, especially empty collections, default branches, rounding, ordering, whitespace, and serialized output. If any test, typecheck, lint, or build check fails, revert the last step immediately and isolate the cause before continuing (max 2 failed attempts on the same step before escalating).

### 4. Commit Only When Requested

Do not commit automatically. If the user asked for a commit, make one focused commit after all checks pass.

### 5. Repeat Until Done — or Stop & Escalate

- **Done**: Stop when the requested target (or in-scope code smell) is resolved and all configured checks (tests, typecheck, lint, build) pass. Leave unrelated code untouched and summarize using the Refactoring Report template in `Examples`.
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

### Before / After (Extract Function)

Before:

```python
def print_invoice(invoice):
    print_banner()
    outstanding = calculate_outstanding(invoice)
    print(f"name: {invoice.customer}")
    print(f"amount: {outstanding}")
```

After:

```python
def print_invoice(invoice):
    print_banner()
    outstanding = calculate_outstanding(invoice)
    print_details(invoice, outstanding)

def print_details(invoice, outstanding):
    print(f"name: {invoice.customer}")
    print(f"amount: {outstanding}")
```

### Refactoring Report Template

```markdown
- Target / Smell: `path/to/file.ext:symbol` (<code smell addressed>)
- Technique Applied: <single technique per step>
- Verification: `<commands run>` (<pass/fail>, boundary cases checked: <cases>)
- Behavior Preserved: Yes / No (<caveats, or `<REDACTED>` if sensitive data appeared>)
- Next Step / Escalation: <remaining in-scope smell, escalation reason, or None>
```

---

## References

All reference snippets use Python to illustrate language-agnostic refactoring mechanics. Read only the guide needed for the current step:

- **Code Smells** (when diagnosing what to refactor): [references/code-smells.md](references/code-smells.md)
- **Composing Methods** (when splitting/inlining functions or clarifying variables): [references/composing-methods.md](references/composing-methods.md)
- **Moving Features** (when relocating logic or data across classes/modules): [references/moving-features.md](references/moving-features.md)
- **Organizing Data** (when replacing primitives, type codes, values, or mutable collections): [references/organizing-data.md](references/organizing-data.md)
- **Simplifying Conditionals** (when flattening, consolidating, tabling, or polymorphicizing branches): [references/simplifying-conditionals.md](references/simplifying-conditionals.md)

## Limitations

- Guide-only skill: does not replace language-specific static analyzers or compiler checks.
- Safe refactoring depends on test coverage; without tests, add narrow characterization tests (or reproducible input/output checks) first, and stop and ask the user for high-risk logic whose behavior cannot be safely inferred.
- Not intended for new feature implementation, behavior-changing bug fixes, read-only self-reviews (use `clean-code`), or benchmark-driven performance optimization (use `performance-optimizer`).

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Tests fail after a step | Behavior changed unintentionally or hidden dependency broke | Revert the step, inspect boundary inputs/side effects, and re-apply in smaller increments |
| No existing tests | Legacy module lacks test harness | Add narrow characterization tests capturing current inputs/outputs before editing; escalate if behavior is unclear for high-risk logic |
| Same step fails twice or public API is affected | Hidden coupling, unclear legacy behavior, or breaking-change boundary reached | Revert the step, stop refactoring, and report the constraint and options to the user |
