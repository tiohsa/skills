# Clean Code & Refactoring Techniques

A practical collection of clean-code design and refactoring techniques for AI coding agent skills (`SKILL.md`). For core philosophy, priorities, and rule hierarchy, see [SKILL.md](../SKILL.md).

---

## 1. Naming

- **Intention-Revealing Names**: Choose names that clearly convey what something represents and does without needing to read the implementation or comments (e.g., `d` → `elapsedTimeInDays`).
- **Pronounceable & Searchable Names**: Avoid abbreviations and single-letter variables that cannot be spoken aloud or easily grepped (limit single-letter names to very short loop counters like `i, j`).
- **Name Length Proportional to Scope**: Keep local variables in narrow scopes short; use more specific, descriptive names for wider scopes (classes, public methods, module-level symbols).
- **Avoid Encodings & Hungarian Notation**: Avoid embedding types or prefixes like `strName` or `m_count`, and avoid noise such as `I` prefixes on interfaces.
- **Remove Unnecessary Context**: Do not repeat words in member names that are already obvious from the class or package name (e.g., `addressCity` in `Address` → `city`).
- **Consistent Parts of Speech & Prefixes**: Use nouns for classes and variables, verbs for functions, and `is` / `has` / `can` / `should` for booleans.
- **One Word per Concept (Ubiquitous Language)**: Do not mix `fetch`, `retrieve`, and `get` for the same operation; keep vocabulary consistent across the project. Avoid puns or inside jokes.
- **Proactive Symbol Renaming**: When a requirement change causes a name to drift from reality, immediately update it across the codebase using rename-symbol tooling.

---

## 2. Functions

- **Single Responsibility & Small Size**: Keep each function focused on one responsibility, aiming for 20–30 lines or fewer (fitting on a single screen).
- **One Level of Abstraction & Stepdown Rule**: Keep statements within a function at a single level of abstraction, ordered from top to bottom so the file reads from high-level overview to low-level details.
- **Minimize Arguments**: Aim for 0–2 arguments, and keep to 3 or fewer.
- **Introduce Parameter Objects**: Group multiple arguments that are frequently passed together into a single meaningful object or record.
- **Eliminate Flag & Selector Arguments**: Avoid functions that switch internal behavior based on a boolean or mode string; split them into separate functions for each role.
- **Avoid Output Arguments**: Avoid mutating values through arguments; return the result instead (or make it a method on the target object if it mutates state).
- **Command-Query Separation (CQS)**: Do not mix state-changing operations (Commands) and information-returning operations (Queries) in the same function.
- **Eliminate Side Effects**: Do not perform hidden state mutations (such as initializing a session or updating globals) that cannot be predicted from the function name.
- **Extract Method**: Extract cohesive blocks, complex loops, or duplicated logic into small, well-named functions to improve caller readability.

---

## 3. Conditionals & Control Flow

- **Encapsulate Conditionals**: Extract multi-condition expressions into a predicate function that expresses intent (e.g., `if (timer.hasExpired() && !timer.isRecurrent())` → `if (shouldBeDeleted(timer))`).
- **Avoid Negative Conditionals**: Avoid negations and double negatives like `!isNotValid()`; prefer affirmative function names and conditions.
- **Introduce Explaining Variables**: For complex expressions or intermediate results not reused enough to warrant a function, assign them to a local variable whose name explains the intent.
- **Encapsulate Boundary Conditions**: Do not scatter boundary calculations like `level + 1` throughout the code; isolate them in a single variable or function.
- **Guard Clauses (Early Return)**: Reject invalid cases and preconditions at the top of the function with immediate `return` or `throw`, keeping `if-else` nesting within 2 levels.
- **Consolidate Conditional Expressions**: Combine consecutive `if` statements that return the same result into a single logical expression and extract it into a predicate function.
- **Table-Driven Methods (Map / Dictionary Replacement)**: Replace long `if-else if` or `switch` chains that merely map keys to values or handlers with a map/dictionary.
- **Replace `switch` / `if` with Polymorphism or `sealed` Types**: When the same type-branching appears in 3 or more places, replace it with type-specific classes (e.g., Strategy) or a `sealed` type with an exhaustive `switch` (omitting `default` so the compiler catches missing cases).
- **Simplify with De Morgan's Laws**: Expand negated parenthesized expressions like `!(a && b)` or encapsulate them in an affirmative predicate function.

---

## 4. Error Handling & Null Safety

- **Prefer Exceptions or Result Types over Error Codes**: Do not return magic error codes like `-1`; represent failures with exceptions or explicit result types (`Result` / `sealed interface`).
- **Extract `try-catch` Blocks**: Separate the `try` body and `catch` handling into distinct functions so normal logic and error handling do not mix.
- **Use Specific Exception Types & Preserve Context**: Avoid throwing generic `Exception`; use specific exception types and always preserve the original message and stack trace when wrapping.
- **Do Not Return `null`**: Return an empty collection, `Optional`, or a Special Case / Null Object instead of `null`.
- **Do Not Pass `null`**: Avoid designing functions that expect `null` arguments; validate explicitly at boundaries (e.g., `IllegalArgumentException`) and fail fast.
- **Include "Cannot Perform" in the Contract**: Instead of having subclasses override a parent method only to throw an exception (LSP violation), model failure cases (e.g., `Cancelled` / `Rejected`) in the return type.
- **Ensure Resource Cleanup (RAII / `try-finally`)**: Ensure files, connections, locks, and similar resources are reliably released or restored upon leaving scope.

---

## 5. Data, Constants & Types

- **Eliminate Magic Numbers & Raw Literals**: Replace hardcoded numbers and strings in conditions or calculations with named constants that convey intent.
- **Prefer Enums over Raw Constants**: Model fixed sets of options or status codes as `enum`s rather than loose constants to gain type safety and attach related logic.
- **Keep Configuration Data at High Levels**: Do not embed configuration values or default constants in low-level functions; hold them in higher layers and pass them in as arguments.
- **Encapsulate Downcasts**: Eliminate type casts with generics where possible, or isolate them inside internal methods hidden from clients.
- **Introduce Value Objects**: Wrap constrained values—such as monetary amounts, date ranges, or email addresses—in dedicated immutable types rather than passing raw primitives.
- **Prefer Immutability**: Default to read-only data and copies to prevent unintended mutations of shared state, and minimize the scope of mutable state.

---

## 6. Classes & OO Design

- **Extract Class (SRP)**: Split bloated classes ("God classes") by the actor or responsibility that drives changes. Do not force unrelated things together just because they currently share values or logic if they change for different reasons.
- **Move Method / Field**: Move methods that primarily manipulate another class's data (Feature Envy) to the class that owns the data.
- **Replace Inheritance with Delegation**: Use delegation instead of inheritance when you only want to reuse part of a base class or when the subclass cannot honor the parent's contract (LSP violation).
- **Replace Constructors with Factory Methods**: When object creation logic is complex or has multiple variants, replace constructors with intention-revealing factory methods.
- **Avoid Transitive Navigation (Law of Demeter)**: Avoid peeking into internal structures via chains like `a.getB().getC().doSomething()`; ask your direct collaborator instead (Tell, Don't Ask).
- **Prefer Structure over Convention**: Instead of relying on operational conventions ("always remember to call this method"), enforce them through abstract methods, the type system, or `sealed` types checked by the compiler.
- **Keep Base Classes Independent of Derivatives**: Never design a parent class that knows about the existence or details of its subclasses.
- **Keep Interfaces Slim (ISP)**: When implementations only throw `UnsupportedOperationException` or test mocks accumulate unused methods, split the interface by client purpose.

---

## 7. Coupling & Legacy Code

- **Eliminate Artificial Coupling**: Do not place constants, enums, or utility functions in unrelated classes; put them in the module that owns that responsibility.
- **Make Logical Dependencies Physical**: Eliminate implicit assumptions ("this constant must match that other class") by making the dependency explicit via method calls or arguments.
- **Make Temporal Coupling Explicit**: When "call A before B" is required, have A return a value that B requires as an argument so the compiler catches ordering mistakes.
- **Replace Bidirectional Associations with Unidirectional Ones**: Cut unnecessary mutual references and organize dependencies in a single direction.
- **Dependency Injection (DIP / DI)**: Do not directly `new` external I/O (DB, email, etc.) or call `now()` / random generators inside business logic; inject interfaces, `Clock`, or generators via constructors.
- **Isolate Dependencies with Seams**: For hard-to-test legacy code, introduce swappable boundaries—such as parameterizing constructors, extracting interfaces, or extracting implementations—before modifying behavior.
- **Wrap Third-Party Boundaries**: Do not expose external library or framework APIs directly across the entire application; isolate them behind thin wrappers or adapters.

---

## 8. Layout, Formatting & Comments

- **Vertical Separation**: Declare local variables right before their first use, and place closely related functions (callers and callees) near each other in the file.
- **Enforce Consistency**: Write similar operations in the same style and idioms throughout the project.
- **Delete Dead Code & Commented-Out Code Immediately**: Remove unused functions, variables, commented-out code, and noise (such as redundant default constructors); rely on VCS for history.
- **Prefer Self-Documenting Code; Comment Only "Why"**: Express "What" through naming and function extraction; limit comments to "Why", warnings, complex algorithms, and public API docstrings.
- **Eliminate Bad Comments**: Do not write redundant comments, outdated comments, changelogs, closing-brace comments, or emotional vents.

---

## 9. Testing, TDD & Quality Gates

- **TDD Cycle (Red → Green → Refactor)**: Write a failing test → make it pass with minimal implementation (obvious implementation / Fake It / triangulation) → remove formal and semantic duplication while keeping tests green.
- **F.I.R.S.T. Principles**: Keep tests Fast, Independent, Repeatable, Self-Validating, and Timely.
- **Given-When-Then Structure**: Keep test code as clean as production code, following Arrange-Act-Assert / Given-When-Then structure and one concept per test.
- **Thorough Boundary & Regression Testing**: Focus on boundary conditions and do not skip seemingly obvious tests. Bugs tend to cluster, so add thorough regression tests wherever a bug is found.
- **Reproducible Builds & Test Verification**: Maintain a state where builds, lints, and tests can be verified reproducibly using the repository's defined commands.
- **Keep Safeguards Intact**: Never disable or comment out compiler warnings, lint rules, or failing tests to get past them.
- **Separate Implementation from Refactoring**: Do not add features and refactor simultaneously; separate them into distinct steps or commits so tests pass at every stage.

---

## Appendix: Self-Review Checklist (Detection Sign → Fix Action)

After changing code and before review, self-audit using the following detection signs (smell indicators). The target repository's `AGENTS.md`, linters, and language idioms take precedence.

| Area | Detection Sign (Before) | Fix Action (After) |
| :--- | :--- | :--- |
| **Conditionals** | `if` contains 2+ `&&` / `\|\|` operators, or makes you pause to parse | Extract into an affirmative predicate function (`is...` / `should...`) or an explaining variable |
| **Negatives** | Double negatives or negative names like `!isNot...` or `if (!isInvalid)` | Invert to an affirmative function/variable name |
| **Nesting** | `if` / `for` / `try` nested 3+ levels deep | Flatten with guard clauses (early returns) or extract inner blocks into functions |
| **Functions** | Over 30 lines, 4+ arguments, or boolean flag arguments | Split the function, introduce a parameter object, or split by role |
| **Constants** | Hardcoded numbers/strings in conditions (e.g., `status === 2`) | Replace with a named constant or Enum |
| **SRP** | One class changes for different roles/departments, or test setup is huge | Split into classes or modules by actor/reason to change |
| **OCP** | Same `switch` / `if` duplicated in 3+ places, or `default -> throw` to catch misses | Replace with polymorphic classes or a `sealed` type + exhaustive `switch` |
| **LSP** | Callers use `instanceof` branches, or subclass overrides parent method only to throw | Stop using inheritance, or include the "cannot perform" case in the parent's contract (e.g., return type) |
| **ISP** | Implementations only throwing `UnsupportedOperationException`, or mocks with many unused methods | Split the interface into smaller ones by client purpose |
| **DIP** | Business logic directly `new`s external dependencies or calls current time / random | Inject interfaces, `Clock`, or random generators via constructor arguments |
| **Over-Engineering** | Proliferation of single-implementation interfaces with no planned swap | Revert to concrete classes |
| **Noise** | Unused code or commented-out code remains | Delete immediately; rely on VCS for history |
