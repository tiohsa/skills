---
name: test-driven-development
description: Use when implementing features or fixing bugs with TDD (Red-Green-Refactor), unit tests, or mocks. Do not use for doc-only edits or test runner setup.
metadata:
  author: "agent-skills-installer"
  version: "1.0.0"
  tags:
    - tdd
    - testing
    - unit-tests
    - mocking
---

# Test-Driven Development

## Purpose

Guide a test-first development workflow where failing tests are written before production code and verified continuously through Red-Green-Refactor cycles.

## Prerequisites

- A working test runner for the project's language and framework (e.g., `pytest`, `jest`, `vitest`, `rspec`).
- Knowledge of the expected inputs, outputs, and edge cases for the feature under test.

## Instructions

1. **Discover conventions and test command:** Inspect project configuration (e.g., `pyproject.toml`, `package.json`, `Makefile`) and existing test files to identify the test runner command and existing test naming/structure conventions. Follow existing repository conventions first.
2. **Red:** Write the smallest failing test for the next expected behavior using the AAA (Arrange, Act, Assert) pattern. For bug fixes, write a failing test that reproduces the bug before changing production code. Consult [unit-testing.md](references/unit-testing.md) for assertions/test categories and [mocking.md](references/mocking.md) when isolating external boundaries.
3. **Verify failure:** Run the test command to confirm the new test fails for the expected reason before writing production code. If tests cannot be executed in the current environment, stop before Step 4 (do not write production code or claim pass/fail)—explicitly report that tests were not run, provide the exact test command, and ask the user to confirm the Red state or approve proceeding.
4. **Green:** Write only the minimum production code required to make the failing test pass, then run both the new test and related existing tests to verify no regressions.
5. **Refactor:** Remove duplication and improve structure without changing external behavior while keeping the relevant test suite passing, then repeat for the next requirement. When tests need fixtures, parameterized cases, or test data factories, consult [test-patterns.md](references/test-patterns.md).

## The Three Laws of TDD

1. **Do not write production code without a failing test**
2. **Write only the minimum test needed**
3. **Write only the minimum production code needed to pass the test**

---

## Writing Tests

### AAA Pattern

```python
def test_calculate_total():
    # Arrange
    cart = ShoppingCart()
    cart.add_item(Item("Apple", 100))
    cart.add_item(Item("Banana", 50))

    # Act
    total = cart.calculate_total()

    # Assert
    assert total == 150
```

See [unit-testing.md](references/unit-testing.md) for assertion syntax, test categories (normal, error, boundary, edge cases), language-specific framework structures (pytest, Jest, RSpec), FIRST principles, and the testing pyramid.

---

## Test Naming

Follow the repository's existing test naming convention first. If no convention exists, use language-idiomatic defaults:

- **Python:** `test_<feature>_<state>_<expected_result>` (snake_case)
- **JavaScript / TypeScript (Jest / Vitest):** `describe('<Unit>', () => { it('<behavior>', ...) })`

### Examples of Good vs. Unclear Names

```python
# Unclear
def test_user():
    ...

# Clear (Python)
def test_create_user_with_valid_email_succeeds():
    ...

def test_create_user_with_duplicate_email_raises_error():
    ...
```

```typescript
// Clear (TypeScript / Jest)
describe('UserService', () => {
  it('creates a user with a valid email', () => {
    ...
  });

  it('throws an error for a duplicate email', () => {
    ...
  });
});
```

---

## Mocks and Stubs

- **Boundary rule:** Mock or stub only external boundaries (network/API calls, database/filesystem I/O, system clock, randomness, third-party services). Do not mock internal domain functions or private implementation details.
- **Injection first:** Prefer dependency injection over module patching (`@patch` / `jest.mock`); use patching only for legacy or global external boundaries that cannot be injected.

Read [mocking.md](references/mocking.md) when choosing between test double types (Mock, Stub, Spy, Fake, Dummy) or checking library-specific syntax.

### Basic Usage

```python
# Python (unittest.mock - Dependency Injection)
from unittest.mock import Mock

def test_send_notification_calls_email_service():
    email_service = Mock()
    notifier = Notifier(email_service)

    notifier.send("user@example.com", "Hello")

    email_service.send.assert_called_once_with("user@example.com", "Hello")
```

```python
# Fallback for non-injectable external boundaries only
from unittest.mock import patch

@patch('mymodule.external_api')
def test_fetch_data_with_mock_api(mock_api):
    mock_api.get.return_value = {"data": "test"}

    result = fetch_data()

    assert result == {"data": "test"}
```

```typescript
// TypeScript (Jest - Dependency Injection)
it('calls email service', () => {
  const emailService = { send: jest.fn() };
  const notifier = new Notifier(emailService);

  notifier.send('user@example.com', 'Hello');

  expect(emailService.send).toHaveBeenCalledWith('user@example.com', 'Hello');
});
```

---

## TDD Practice Example

### Cycle 1 — Non-multiples (Red → Green)

```python
# Red: write the first failing test and verify the expected failure
def test_fizzbuzz_returns_number_as_string():
    assert fizzbuzz(1) == "1"
    assert fizzbuzz(2) == "2"
# Result: FAILED - NameError: name 'fizzbuzz' is not defined

# Green: write only the minimum code to pass
def fizzbuzz(n: int) -> str:
    return str(n)
# Result: PASSED (1 passed)
```

### Cycle 2 — Multiples of 3 (Red → Green)

```python
# Red: add a failing test for multiples of 3 before writing production code
def test_fizzbuzz_returns_fizz_for_multiples_of_3():
    assert fizzbuzz(3) == "Fizz"
    assert fizzbuzz(6) == "Fizz"
# Result: FAILED - AssertionError: assert '3' == 'Fizz'

# Green: add the minimal branch to pass
def fizzbuzz(n: int) -> str:
    if n % 3 == 0:
        return "Fizz"
    return str(n)
# Result: PASSED (2 passed)
```

### Cycle 3 — Multiples of 5 (Red → Green)

```python
# Red: add a failing test for multiples of 5
def test_fizzbuzz_returns_buzz_for_multiples_of_5():
    assert fizzbuzz(5) == "Buzz"
# Result: FAILED - AssertionError: assert '5' == 'Buzz'

# Green: add the minimal branch to pass
def fizzbuzz(n: int) -> str:
    if n % 3 == 0:
        return "Fizz"
    elif n % 5 == 0:
        return "Buzz"
    return str(n)
# Result: PASSED (3 passed)
```

### Cycle 4 — Multiples of 15 (Red → Green)

```python
# Red: add a failing test for multiples of 15
def test_fizzbuzz_returns_fizzbuzz_for_multiples_of_15():
    assert fizzbuzz(15) == "FizzBuzz"
# Result: FAILED - AssertionError: assert 'Fizz' == 'FizzBuzz'

# Green: handle multiples of 15 to pass all tests
def fizzbuzz(n: int) -> str:
    if n % 15 == 0:
        return "FizzBuzz"
    elif n % 3 == 0:
        return "Fizz"
    elif n % 5 == 0:
        return "Buzz"
    return str(n)
# Result: PASSED (4 passed)
```

### Refactor (All Tests Passing)

Simplify the branching duplication into string accumulation without changing behavior, then re-run the full suite.

```python
def fizzbuzz(n: int) -> str:
    result = ""
    if n % 3 == 0:
        result += "Fizz"
    if n % 5 == 0:
        result += "Buzz"
    return result or str(n)
# Result: PASSED (4 passed)
```

---

## References

- **Unit Testing**: [unit-testing.md](references/unit-testing.md) — Read when choosing assertions, test categories (normal/error/boundary/edge), language-specific framework syntax, FIRST principles, or test pyramid guidance.
- **Mocks and Stubs**: [mocking.md](references/mocking.md) — Read when selecting test double types (Mock, Stub, Spy, Fake, Dummy) or using mocking libraries in Python, TypeScript, or Ruby.
- **Test Patterns**: [test-patterns.md](references/test-patterns.md) — Read when structuring fixtures/setup-teardown, parameterized tests, test data factories, custom helpers, or avoiding test anti-patterns.

## Limitations

- Guide-only skill: does not configure or install project test frameworks.
- Over-mocking internal implementation details can couple tests to structure and hinder refactoring.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Test passes immediately in Red phase | Assertion is missing, tautological, or testing existing behavior | Verify the test asserts the new requirement and fails before production code changes |
| Flaky or order-dependent tests | Shared mutable state, wall-clock time, or external network calls | Isolate state per test and inject/stub time, randomness, and external I/O |
| Test runner unavailable or blocked by environment | Missing runtime, unconfigured runner, or sandbox restriction | Stop before writing production code and do not claim pass/fail; report that tests were not executed, provide the exact test command, and ask the user to confirm Red or approve proceeding |
