---
description: Inspect any greenfield or brownfield repository, prioritize already-installed linters/type-checkers/test-runners (or recommend standard ones if missing), and generate deterministic architecture guardrails (Clean Architecture for greenfield, ratchet-mode adaptation for brownfield), anti-pattern-blocking test lint rules, modular LLM rules (AGENTS.md + agents/rules/), and a runtime verification harness. 新規リポジトリのClean Architecture構成や既存リポジトリのガードレール化、テストアンチパターン防止のLinterルール・依存境界・検証基盤の自動セットアップ時に使用する。
metadata:
    author: custom
    github-path: skills/agent-first-architecture
    github-ref: refs/heads/main
    github-repo: https://github.com/tiohsa/skills
    github-tree-sha: d37b2c27b8dfdd71685a6f945088101593723a0f
    tags:
        - architecture
        - clean-architecture
        - guardrails
        - linting
        - testing
        - verification
        - agents-md
    version: 2.3.0
name: agent-first-architecture
---
# Agent-First Architecture & Guardrail Generator

Bootstrap or harden any greenfield or brownfield repository so that the shortest path for an AI coding agent is also the safest, cleanest, and most verifiable path. Prioritize existing project conventions and installed tooling over introducing redundant dependencies.

## Bundled Templates (Level 3 Progressive Disclosure)

Use the templates bundled in this skill directory as the canonical structure when generating files for a target repository:

- `./templates/AGENTS.md.tmpl` — Concise (<100 lines) repository entrypoint covering folder map, `SPEC.md` freeze workflow, test integrity rules, single verification command, and the Three-Strike Rule.
- `./templates/rule-template.md` — Cal.com-style modular rule template with YAML frontmatter, rationale, and Incorrect/Correct code examples.
- `./templates/testing-rules.md` — Ready-to-instantiate rule file (`agents/rules/testing-anti-patterns.md`) blocking the 5 canonical AI test anti-patterns with Incorrect/Correct examples.
- `./templates/feature-map.json` — User-perspective feature, route/command, selector, invariant, and performance budget registry.
- `./templates/verify-cli.mjs` — Reference single-command verification runner wrapping static checks, tests, and runtime checks into structured JSON output.

## When to Use

- Bootstrapping a new (greenfield) repository with Clean Architecture directory boundaries, static guardrails (including test-quality lints), modular LLM rules, and runtime verification.
- Retrofitting an existing (brownfield) repository with architectural boundaries, ratchet-mode lint rules, modular `AGENTS.md` / `agents/rules/`, and a verification harness without breaking existing framework conventions.
- User explicitly specifies a target stack/toolset or asks to auto-detect and configure guardrails for the current repo.

## Core Principles

1. **Discover and Reuse Before Adding:** Always inspect the repository first. Reuse installed linters, formatters, type checkers, test runners, and task runners. Only recommend or add new tools when a required guardrail capability (such as dependency-boundary checking, AST test lints, or browser/CLI verification) is genuinely absent.
2. **Inverted Trust Pyramid (Strongest Determinism First):**
   - **Layer 1 - Directory & API Boundaries:** Strict dependency direction, feature colocation, explicit public entry points (`index.*` / `public.*`), and a dedicated `infrastructure/` or `core/` wrapper for low-level/nuance-heavy APIs.
   - **Layer 2 - Static Analysis & CI Gates:** Dependency-direction checks, restricted-API lints with guided remediation messages, **test anti-pattern lints**, and suppression-comment bans.
   - **Layer 3 - Runtime Verification Harness:** `verification/feature-map.json` + a single deterministic verification command wrapping existing test/E2E runners and emitting structured JSON evidence (`status`, `totalDurationMs`, `timestamp`, `checks`; with `metrics`, `artifacts`, and performance budget checks as optional extensions when E2E telemetry is integrated).
   - **Layer 4 - Modular Prose Rules:** Minimal `AGENTS.md` (<100 lines) + atomic `agents/rules/{section}-{rule}.md` files with YAML frontmatter and Incorrect/Correct code examples.
3. **Greenfield (Standard / Lite) & Brownfield-Safe Ratcheting:**
   - **Greenfield Standard:** For medium-to-large or domain-rich apps, organize source code strictly along 4-layer Clean Architecture dependency rules (`domain` -> `application` -> `adapters` -> `infrastructure`), keeping inner layers completely independent of frameworks, UI, and databases.
   - **Greenfield Lite:** For small-to-medium apps, CLI tools, or simple CRUD services, use a feature-sliced layout (`src/features/<feature-id>/{index.*, internal/}`, `src/core/`, `src/entry-points/`, `src/contracts/`) that enforces feature encapsulation without 4-layer boilerplate.
   - **Brownfield:** Never force a big-bang rewrite. Preserve native framework roots (e.g., Rails `app/`, Next.js `src/app/`, .NET projects), baseline existing violations (Ratchet Mode), and apply strict rules to all new or modified features.
4. **Actionable Diagnostics & Pragmatic Comments:** Ban lint/type suppression directives (`eslint-disable`, `@ts-ignore`, `# rubocop:disable`, `#[allow(...)]`) in product and test code outside `infrastructure/` or `core/`, and make lint messages name the approved replacement. Allow concise "Why" comments explaining domain invariants, while banning excuse/workaround comments.
5. **Deterministic Test Quality & SPEC Traceability:** Prevent AI coding agents from writing tautological, over-mocked, weakly-asserted, or bloated copy-paste tests via static/AST lint rules at initial setup, and prevent happy-path-only coverage via `SPEC.md` boundary-case traceability and review verification.

## Step-by-Step Workflow

### Step 1: Repository & Toolchain Discovery (Mandatory First Step)

Scan the repository root and manifest files before proposing or generating any files:

1. **Detect Mode:**
   - **Greenfield Standard (Option A1):** Empty or minimal starter files for medium-to-large systems, complex business domains, or multi-adapter backends -> apply 4-layer Clean Architecture layout.
   - **Greenfield Lite (Option A2):** Empty or minimal starter files for small-to-medium apps, CLI tools, or simple CRUD services -> apply feature-sliced layout (`src/features/<feature-id>/{index.*, internal/}`).
   - **Brownfield (Option B):** Existing source code / framework structure -> adapt boundaries to existing roots and enable baseline/ratchet mode.
2. **Detect Stack & Installed Tools:**
   - **JS / TS (`package.json`):** Check for Biome, ESLint, Oxlint, TypeScript (`tsc`), `dependency-cruiser`, `eslint-plugin-vitest` / `eslint-plugin-jest`, Vitest, Jest, Playwright, Cypress.
   - **Ruby / Rails (`Gemfile`):** Check for RuboCop, `rubocop-rspec`, Packwerk, Brakeman, RSpec, Minitest, Capybara.
   - **Python (`pyproject.toml`, `requirements*.txt`):** Check for Ruff (including `PT` flake8-pytest-style rules), Flake8, Mypy, Pyright, `import-linter`, Pytest, Playwright.
   - **Rust (`Cargo.toml`):** Check for Clippy, workspace crate boundaries, `cargo nextest` / `cargo test`.
   - **.NET (`*.csproj`, `*.sln`):** Check for `.editorconfig`, Roslyn analyzers, ArchUnitNET / NetArchTest, xUnit / NUnit.
   - **User Overrides:** If the user explicitly names preferred tools or target stacks, honor those first.
3. **Gap Analysis & Recommendation:**
   - Map each guardrail requirement (including test anti-pattern lints) to an **already-installed tool** whenever possible.
   - If a capability is missing (e.g., no dependency-boundary checker, no test lint rules, or no E2E driver), propose the single most standard, lightweight option for that ecosystem.
4. **Phase Gate (User Confirmation):**
   - Present the **Discovery Summary** (selected mode: Greenfield Standard / Greenfield Lite / Brownfield, detected stack & reused tools, proposed tool/package additions, and planned directory layout) and **wait for user confirmation** before creating or modifying repository files in Steps 2–5.

### Step 2: Generate Directory & Boundary Blueprint

#### Option A1: Greenfield Standard (4-Layer Clean Architecture)

Structure the repository so dependencies always point inward (`infrastructure` -> `adapters` -> `application` -> `domain`) and feature logic is colocated:

```text
repo-root/
├── AGENTS.md                       # Generated from ./templates/AGENTS.md.tmpl
├── agents/
│   └── rules/                      # Modular rules based on ./templates/rule-template.md
│       ├── _sections.md
│       ├── _template.md
│       ├── architecture-clean-dependencies.md
│       ├── quality-guardrails.md
│       └── testing-anti-patterns.md # Generated from ./templates/testing-rules.md
├── src/
│   ├── domain/                     # Enterprise business rules: Entities, Value Objects, Domain Events, Repository Interfaces (zero external dependencies)
│   ├── application/                # Application business rules (Use Cases / Interactors)
│   │   ├── _reference-example/     # Golden reference use-case feature + golden tests for agents to imitate
│   │   └── <feature-id>/
│   │       ├── index.*             # Sole public contract (Input/Output DTOs & UseCase interfaces)
│   │       └── internal/           # Private use-case implementation & domain orchestration
│   ├── adapters/                   # Interface Adapters (Controllers, Presenters, Gateways, Repository Implementations)
│   │   ├── inbound/                # HTTP handlers, CLI commands, UI views/components
│   │   └── outbound/               # Persistence adapters, external API clients implementing domain ports
│   ├── infrastructure/             # Frameworks & Drivers (DB connections, web server setup, DI composition root, low-level SDK wrappers)
│   └── contracts/                  # Shared cross-boundary schemas & DTOs (e.g., UI <-> API)
├── verification/
│   ├── feature-map.json            # Generated from ./templates/feature-map.json
│   └── verify-cli.*                # Adapted from ./templates/verify-cli.mjs (or stack-native script)
└── .github/CODEOWNERS              # Or solo/local Git hook / CI diff guard for rules & verification/
```

#### Option A2: Greenfield Lite (Feature-Sliced Modular Layout)

For small-to-medium apps, CLI tools, or simple CRUD services where 4 layers add unnecessary indirection, organize around feature modules with strict `index.*` / `internal/` boundaries (`entry-points` -> `features/<id>/index.*` -> `core`):

```text
repo-root/
├── AGENTS.md                       # Generated from ./templates/AGENTS.md.tmpl (Lite paths)
├── agents/
│   └── rules/                      # Modular rules based on ./templates/rule-template.md
│       ├── _sections.md
│       ├── _template.md
│       ├── architecture-boundaries.md
│       ├── quality-guardrails.md
│       └── testing-anti-patterns.md # Generated from ./templates/testing-rules.md
├── src/
│   ├── entry-points/               # HTTP routes, CLI commands, or UI views
│   ├── features/
│   │   ├── _reference-example/     # Golden reference feature + golden tests
│   │   └── <feature-id>/
│   │       ├── index.*             # Sole public contract
│   │       └── internal/           # Private feature implementation (forbidden outside this feature)
│   ├── core/                       # Wrapped low-level SDKs, DB client, shared runtime helpers
│   └── contracts/                  # Shared cross-boundary schemas & DTOs
├── verification/
│   ├── feature-map.json            # Generated from ./templates/feature-map.json
│   └── verify-cli.*                # Adapted from ./templates/verify-cli.mjs (or stack-native script)
└── .github/CODEOWNERS              # Or solo/local Git hook / CI diff guard for rules & verification/
```

#### Option B: Brownfield (Existing Framework Adaptation)

Preserve existing framework roots (such as Rails `app/` or Next.js `src/app/`) without moving legacy files, and replace the path placeholders in `./templates/AGENTS.md.tmpl` with the repository's actual paths:

```text
repo-root/
├── AGENTS.md                       # Generated from ./templates/AGENTS.md.tmpl
├── agents/
│   └── rules/
│       ├── _sections.md
│       ├── _template.md
│       ├── architecture-boundaries.md
│       ├── quality-guardrails.md
│       └── testing-anti-patterns.md # Generated from ./templates/testing-rules.md
├── core/                           # Approved wrapper location for low-level/nuance-heavy APIs
├── <existing-src-or-app-root>/
│   ├── entry-points/               # Mapped to existing routes/controllers
│   ├── features/                   # New/refactored features + golden tests colocated here
│   │   ├── _reference-example/
│   │   └── <feature-id>/
│   │       ├── index.*             # Sole public interface
│   │       └── internal/           # Private implementation
│   └── contracts/                  # Shared schemas/types
├── verification/
│   ├── feature-map.json
│   └── verify-cli.*
└── .github/CODEOWNERS
```

### Step 3: Configure Deterministic Static Guardrails (Code + Tests)

Using the detected (or user-approved) tools, generate concrete configuration updates covering both product code and test suites:

1. **Clean Architecture & Boundary Enforcement:**
   - **Greenfield Standard:** Forbid imports from `domain/` to `application/`, `adapters/`, `infrastructure/`, or external framework packages. Forbid imports from `application/` to `adapters/` or `infrastructure/`.
   - **Greenfield Lite:** Forbid imports from `core/` to `features/` or `entry-points/`. Enforce feature encapsulation via `src/features/<feature-id>/index.*`.
   - **All Modes:** Block cross-feature imports into `features/<other>/internal/*` (or `application/<other>/internal/*`), forcing access through `index.*`.
   - Tool mapping: `eslint-plugin-boundaries` / `no-restricted-imports` / `dependency-cruiser` (JS/TS), `import-linter` (Python), `packwerk` or custom RuboCop cop (Rails), crate visibility (Rust), NetArchTest (C#).
2. **Test Anti-Pattern Lint Rules (Static / AST — Mandatory in Initial Setup):**
   Configure static lint rules in `tests/` and `**/*.{test,spec}.*` to mechanically block the 4 statically-detectable AI testing anti-patterns:
   - **Anti-Pattern 1 (Tautology / Testing Private Internals):** Forbid test files from importing `*/internal/*` directly; require testing observable behavior via public entry points (`index.*` or inbound adapters).
   - **Anti-Pattern 2 (Excessive Mocking / Mock-Only Tests):** Restrict module-level mocking (`vi.mock`, `jest.mock`, `unittest.mock.patch`, `allow_any_instance_of`) on internal domain/application/feature modules; allow test doubles only at `adapters/outbound/` or external I/O boundaries, and warn on spy-only assertions (`toHaveBeenCalledWith`) lacking state/output verification.
   - **Anti-Pattern 3 (Weak / Hollow Assertions):** Ban bare existence/exception assertions without specific values or error types/messages (e.g., flag standalone `expect(x).toBeDefined()`, bare `expect(() => ...).toThrow()` without matcher args, Ruff `PT011`/`PT012`, `RSpec/UnspecifiedException`).
   - **Anti-Pattern 5 (Copy-Paste Test Bloat):** Enforce maximum assertions per test case (e.g., `vitest/max-expects` / `jest/max-expects` <= 5, `RSpec/MultipleExpectations`, max test function lines <= 40) and point developers/agents to `_reference-example/` instead of legacy tests.
3. **SPEC Traceability & Review Verification (Anti-Pattern 4: Happy-Path Bias):**
   Boundary-case completeness cannot be reliably verified by AST linting alone; separate it from static lint requirements and enforce it as a **SPEC traceability & review verification requirement**:
   - Require every feature test suite to trace directly to `SPEC.md` acceptance criteria and boundary/failure cases (empty inputs, invalid permissions, boundary dates/values, failure paths) alongside happy-path tests.
   - Document this requirement in `agents/rules/testing-anti-patterns.md` and `AGENTS.md`, provide a golden example in `_reference-example/`, and verify coverage during code review (e.g., `code-review-gate`).
4. **Restricted APIs & Guided Messages:**
   - Restrict raw timers, raw SQL, unsafe/low-level hooks, or direct I/O in domain/application/product code; point lint error messages directly to `infrastructure/` or `core/` helpers.
5. **Anti-Suppression Rules:**
   - Disallow lint/type suppression directives (`eslint-disable`, `@ts-ignore`, `# rubocop:disable`, `#[allow(...)]`) in both product and test code, exempting `infrastructure/` / `core/` and generated files.
6. **Ratchet Baseline (Brownfield):**
   - Generate or document the baseline command (e.g., `rubocop --auto-gen-config`, ESLint baseline/suppression list, Ruff/import-linter baseline) so CI blocks 100% of new code and test violations immediately.

### Step 4: Generate Modular LLM Rules (`AGENTS.md` & `agents/rules/`)

1. **`AGENTS.md`:** Instantiate `./templates/AGENTS.md.tmpl` tailored to the repo's exact paths and commands (<100 lines):
   - Directory map & dependency direction rules.
   - Pre-implementation `SPEC.md` freeze workflow (linking `spec-author` / `SPEC.md` acceptance criteria to implementation).
   - Test anti-pattern prevention summary & pointer to `agents/rules/testing-anti-patterns.md` and `_reference-example/`.
   - Single verification command (`verify:all` / `bin/verify`).
   - Three-Strike Rule: Any review correction repeated 2+ times must be promoted into a static lint rule or `infrastructure/` / `core/` primitive.
2. **`agents/rules/{section}-{rule-name}.md`:**
   - Copy `./templates/rule-template.md` to `agents/rules/_template.md`.
   - Instantiate `./templates/testing-rules.md` as `agents/rules/testing-anti-patterns.md` adapted to the repo's test framework.
   - Create starter rules (`architecture-*.md`, `quality-*.md`) with YAML frontmatter, rationale ("Why"), and concrete `**Incorrect:**` / `**Correct:**` snippets in the repo's language.

### Step 5: Build the Runtime Verification Harness (`verification/`)

1. **`verification/feature-map.json`:** Instantiate `./templates/feature-map.json` with `features[]` containing `id`, `entryPoint`, stable selectors (`data-feature`, `data-action`), `flows`, `invariants`, and optional `performanceBudget` thresholds (latency, memory, or frame render thresholds for E2E integration).
2. **`verification/verify-cli` (and package/task script `verify:all`):**
   - Adapt `./templates/verify-cli.mjs` (or generate a native Python/Ruby/Shell equivalent matching the repo's runtime) to wrap existing static checks (including test anti-pattern lints), unit/integration tests, and optional E2E/smoke tests into one deterministic command.
   - Validate that `verification/feature-map.json` is valid JSON containing a `features` array and that at least one verification command (`VERIFY_*_CMD`) is configured (preventing silent zero-check passes).
   - Emit the base structured JSON summary (`status`, `totalDurationMs`, `timestamp`, `checks[]`) and exit `0` only when at least one check ran, `feature-map.json` is valid, and all checks pass. Performance budget enforcement and `metrics` / `artifacts` output fields are optional extensions to add when integrating a browser/E2E runner.
3. **Anti-Tampering (Team & Solo/Local Environments):**
   - **Team / PR-based repositories:** Add `.github/CODEOWNERS` entries requiring human code-owner review for linter configs, dependency rules, `agents/rules/`, and `verification/`.
   - **Solo / local-only environments:** Since `CODEOWNERS` alone does not block self-merged or local commits, configure a local Git hook (`.githooks/pre-commit` or Husky/Lefthook) or a CI protected-path diff check (`git diff --name-only`) that rejects modifications to linter configs, dependency rules, `agents/rules/`, and `verification/` unless an explicit human override (e.g., `ALLOW_GUARDRAIL_EDIT=1` or an approved PR label) is provided.

## Output Checklist

When executing this skill on a target repository, deliver:
1. **Discovery Summary (Phase 1 Gate):** Detected mode (Greenfield Standard / Greenfield Lite / Brownfield), stack, reused tools, and any recommended additions (wait for confirmation before file generation).
2. **Directory & Migration Plan:** Exact paths adapted to the repo.
3. **Ready-to-Apply Config & Rule Files:** Linter/boundary/test-anti-pattern configs, `AGENTS.md`, `agents/rules/_template.md` + `agents/rules/testing-anti-patterns.md` + starter rules, `_reference-example/`, `verification/feature-map.json`, `verification/verify-cli`, and `CODEOWNERS` or local Git hook / CI diff guard snippet.
4. **Single Verification Command:** Exact command to run and validate the setup end-to-end.
