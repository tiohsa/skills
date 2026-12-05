---
name: karpathy-guidelines
description: Use when writing, reviewing, or refactoring code to reduce LLM coding mistakes, avoid overcomplication, make surgical changes, and verify goals.
license: MIT
metadata:
  author: "skills-maintainers"
  tags:
    - coding-guidelines
    - refactoring
    - code-review
    - best-practices
---

# Karpathy Guidelines

## Purpose

Behavioral guidelines to reduce common LLM coding mistakes, derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding pitfalls.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## Prerequisites

- A coding, code review, or refactoring task with an identifiable codebase or requirements.

## Instructions

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## Examples

**Goal-driven plan before implementing:**

```text
1. Add input validation for empty/malformed payloads -> verify: unit tests for invalid inputs fail then pass
2. Update handler to return 400 on validation error -> verify: integration test asserts 400 status
3. Run existing test suite -> verify: all tests pass with no unrelated diffs
```

## Limitations

- Behavioral guidance only; does not automatically run linters, type checkers, or test suites.
- Caution-first rules may add overhead on trivial one-line edits; apply judgment for simple tasks.

## Troubleshooting

- **Error**: Diff includes unrelated formatting or refactored neighbor functions.
  - **Cause**: Violated the Surgical Changes guideline while editing adjacent code.
  - **Solution**: Revert unrelated hunks so every changed line traces directly to the user's request.
- **Error**: Implementation stalls or requires repeated clarification.
  - **Cause**: Requirements were ambiguous or success criteria were too vague ("make it work").
  - **Solution**: Stop, list the conflicting interpretations or assumptions, and ask the user or define concrete test assertions first.