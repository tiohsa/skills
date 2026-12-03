---
name: agent-first-architecture
description: Design and bootstrap agent-first software architectures, dependency boundaries, test-quality lints, modular LLM rules (AGENTS.md + agents/rules/), and verification commands for greenfield or brownfield repositories. Prioritize already-installed linters, type checkers, and test runners. 新規リポジトリのClean Architecture構成や既存リポジトリのガードレール化、テストアンチパターン防止Lint・依存境界・検証基盤の自動セットアップ時に使用する。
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
    version: 2.5.1
---

# Agent-First Architecture & Guardrail Generator

Bootstrap or harden greenfield and brownfield repositories so guardrail-compliant changes become the default path enforced by directory boundaries, standard linters, and a single verification command.

## When to Use

- Bootstrapping a greenfield repository with Clean Architecture or feature-sliced boundaries, static guardrails, modular rules, and verification commands.
- Retrofitting a brownfield repository with architectural boundaries, ratchet-mode lint rules, modular `AGENTS.md` / `agents/rules/`, and verification while preserving existing framework directories.
- Configuring a user-specified stack/toolset or auto-detecting guardrails for the current repository.

## Non-Goals

- Performing automated legacy code rewrites or moving existing brownfield framework files.
- Authoring custom AST linter plugins where standard ecosystem rules do not exist.
- Provisioning CI/CD runners, cloud infrastructure, or replacing SAST/DAST security scanners.
- Forcing a custom Node.js verification wrapper when the repository's native task runner suffices.

## Limits & Trade-offs

- **Tool Parity Varies:** JS/TS (ESLint), Python (Ruff + `import-linter`), and Ruby (RuboCop + Packwerk) provide stronger test-lint coverage than Biome, Oxlint, Rust, or .NET; non-static heuristics fall back to code review.
- **Native First:** Prefer native task runners (`package.json`, `Makefile`) and framework DB transaction rollbacks over bundled JS/TS templates outside E2E-enabled or non-transactional setups.
- **Solo Anti-Tampering:** Local Git hooks can be bypassed by shell commands; solo repos rely on agent-harness write-`deny` rules on guardrail paths.
- **Optional `SPEC.md`:** Teams can trace tests to `SPEC.md` or existing issue/PR acceptance criteria.

## Core Principles

1. **Discover and Reuse Before Adding:** Inspect the repository first and reuse installed linters, type checkers, test runners, and task runners. Propose new tools only when a required capability is absent.
2. **Inverted Trust Pyramid (Strongest Determinism First):**
   - **Layer 1 - Directory & API Boundaries:** Strict dependency direction (`->` means "may import from"), feature colocation, public entry points (`index.*` or `public/*`), and `infrastructure/` or `core/` wrappers for external SDKs and I/O drivers.
   - **Layer 2 - Static Analysis & CI Gates:** Dependency-direction checks, restricted-API lints with replacement hints, standard test-quality lints, and file-level suppression bans.
   - **Layer 3 - Unified Verification Command:** Single repository verification command (defaulting to the repo's native task runner; adding `verification/feature-map.json` + `verify-cli` conditionally when E2E/browser checks run).
   - **Layer 4 - Modular Prose Rules:** Minimal `AGENTS.md` (<100 lines) indexing non-lintable rules in `agents/rules/`.
3. **Greenfield (Standard / Lite) & Brownfield-Safe Ratcheting:**
   - **Greenfield Standard:** Use 4-layer Clean Architecture (`infrastructure -> adapters -> application -> domain`) for multi-adapter or domain-rich systems.
   - **Greenfield Lite:** Use feature-sliced layout (`entry-points -> features/<feature-id> -> core`) where 4 layers add unnecessary indirection.
   - **Brownfield:** Never force a full-repository rewrite. Preserve native framework roots, baseline pre-existing lint debt, and enforce strict boundaries on new features.
4. **File-Level Anti-Suppression & Intent Comments:** Ban file-level suppression directives (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `# type: ignore`, `# noqa`, `# rubocop:disable`, `#[allow(...)]`, `#pragma warning disable`) everywhere. Allow rule-scoped inline suppressions with a justification comment only on external-SDK interop or generated files. Allow concise "Why" comments; ban workaround/excuse comments.
5. **Calibrated Test Quality & Traceability:** Block statically detectable test proxies (such as `*/internal/*` imports and bare assertions) via standard linters, and enforce boundary-case coverage via acceptance-criteria traceability and review.

## Language & Execution Boundaries

- **Output Language:** Match the user's input language for explanations, Discovery Summaries, and newly generated rule docs (`AGENTS.md`, `agents/rules/*.md`), unless an existing repository already uses another primary documentation language.
- **Package Installation Boundary:** Never run package installation commands (`npm install`, `pip install`, `bundle add`, `cargo add`, etc.) without explicit user approval. In Step 1, propose missing tools and wait for confirmation; after approval, output the commands or execute them only if explicitly authorized.

## Bundled Templates

Instantiate bundled templates on demand and replace all `` `<placeholder>` `` paths with actual repository paths:

- [AGENTS.md.tmpl](./templates/AGENTS.md.tmpl) — Concise (<100 lines) repository entrypoint with directory map, rule index, optional `SPEC.md` workflow, test rules, and Three-Strike Rule.
- [rule-template.md](./templates/rule-template.md) — Skill-side template for authoring additional modular rules (do not copy unused into target repos).
- [testing-rules.md](./templates/testing-rules.md) — Ready-to-instantiate rule doc (`agents/rules/testing-anti-patterns.md`) covering 5 AI test anti-patterns (with Incorrect/Correct examples for rules 1–3 and 5).
- [database-rules.md](./templates/database-rules.md) — Optional rule doc (`agents/rules/database-migrations-and-constraints.md`) for repos with relational DBs/migrations; prescribes forward-only migrations, lock-safe constraints, and DB-vs-app boundaries.
- [logging-and-secrets-rules.md](./templates/logging-and-secrets-rules.md) — Recommended rule doc (`agents/rules/logging-and-secrets.md`) prescribing centralized logging wrappers and blocking secrets/PII in logs and agent context.
- [test-support.ts.tmpl](./templates/test-support.ts.tmpl) — Fallback parallel test isolation harness (`tests/support/test-support.ts`, or ported) when native transactional/worker isolation is unavailable.
- [feature-map.json](./templates/feature-map.json) — Conditional E2E feature, selector, flow, invariant, and latency/frame budget registry.
- [verify-cli.mjs](./templates/verify-cli.mjs) — Conditional JSON-reporting verification wrapper for E2E setups (`--help` prints `VERIFY_*_CMD`, `VERIFY_FAIL_FAST=1`, and `VERIFY_STEP_TIMEOUT_MS`).

## Step-by-Step Workflow

### Step 1: Repository & Toolchain Discovery (Mandatory First Step)

Scan the repository root and manifest files before proposing or generating any files:

1. **Detect Mode (Objective Criteria):**
   - **Greenfield Standard (Option A1):** Empty/minimal repo (or fresh framework starter with no domain code) having >= 2 bounded contexts or >= 2 external/inbound adapters -> 4-layer Clean Architecture.
   - **Greenfield Lite (Option A2):** Empty/minimal repo (or fresh starter) with 1 bounded context, CLI tool, or single-adapter CRUD service -> feature-sliced layout.
   - **Brownfield (Option B):** Existing domain/product source code -> preserve framework roots and enable baseline/ratchet mode.
   - **Monorepos & Unlisted Stacks:** Apply boundaries per workspace package (`apps/*`, `packages/*`); for unlisted stacks (e.g., Go, Java/Kotlin), apply the same inward boundary principles using native package visibility (`internal/`) and standard linters (`golangci-lint`, Checkstyle/ArchUnit).
2. **Detect Stack, Capabilities & Installed Tools:**
   - **JS / TS (`package.json`):** Biome, ESLint (`@eslint-community/eslint-plugin-eslint-comments`), Oxlint, `tsc`, `dependency-cruiser`, `eslint-plugin-vitest` / `eslint-plugin-jest`, Vitest, Jest, Playwright, Cypress.
   - **Ruby / Rails (`Gemfile`):** RuboCop, `rubocop-rspec`, Packwerk, Brakeman, RSpec, Minitest, Capybara.
   - **Python (`pyproject.toml`, `requirements*.txt`):** Ruff (`PT` rules), Flake8, Mypy, Pyright, `import-linter`, Pytest, Playwright.
   - **Rust (`Cargo.toml`):** Clippy, workspace crate boundaries, `cargo nextest` / `cargo test`.
   - **.NET (`*.csproj`, `*.sln`):** `.editorconfig`, Roslyn analyzers, ArchUnitNET / NetArchTest, xUnit / NUnit.
   - **Data & Runtime Context:** Detect relational DB/ORM/migrations (triggers [database-rules.md](./templates/database-rules.md)), concurrent integration/DB tests lacking native rollback isolation (triggers [test-support.ts.tmpl](./templates/test-support.ts.tmpl)), and E2E/browser runners (triggers `verification/`).
   - **User Overrides:** Honor explicitly named stacks or tools first.
3. **Gap Analysis:** Map guardrails to installed tools first; if a capability is missing, propose one widely adopted tool with minimal dependencies.
4. **Step 1 Gate (User Confirmation):** Present the Discovery Summary and **wait for user confirmation** before editing files or running install commands:

```markdown
### Discovery Summary (Step 1 Gate)
- **Selected Mode:** <Greenfield Standard | Greenfield Lite | Brownfield Ratchet> (reason)
- **Detected Stack & Context:** <language, framework, DB/migrations: yes/no, concurrent integration/DB tests: yes/no, E2E runner: yes/no>
- **Reused Tools:** <already-installed linters, type checkers, test/E2E runners>
- **Proposed Additions (Approval Required):** <tool + purpose + install command, or "None">
- **Planned Guardrail Files:** <AGENTS.md, agents/rules/*, tests/support/* (if fallback needed), verification/* (if E2E), anti-tampering guard>
- **Confirmation:** Reply to approve (and specify whether I should run package install commands or only output them).
```

### Step 2: Generate Directory & Boundary Blueprint

Keep generated scaffolding minimal: omit `contracts/` unless multiple runtimes share schemas, omit `verification/` unless an E2E runner is configured, and do not generate rule section-index files, rule-authoring templates, dummy example directories under `src/`, or prose rules that duplicate linter checks.

#### Option A1: Greenfield Standard (`infrastructure -> adapters -> application -> domain`)

```text
repo-root/
├── AGENTS.md                       # From ./templates/AGENTS.md.tmpl
├── agents/rules/
│   ├── testing-anti-patterns.md    # From ./templates/testing-rules.md
│   ├── logging-and-secrets.md      # From ./templates/logging-and-secrets-rules.md
│   └── database-migrations-and-constraints.md # If DB/migrations present
├── src/
│   ├── domain/                     # Entities, Value Objects, Domain Events, Port Interfaces (zero external imports)
│   ├── application/<feature-id>/   # Public entry (index.* or public/*) + internal/ (private orchestration)
│   ├── adapters/{inbound,outbound}/# Inbound handlers & outbound repository/API implementations
│   ├── infrastructure/             # DB wiring, DI composition root, logging/ wrapper, external SDK wrappers
│   └── contracts/                  # Conditional: shared DTOs across runtime boundaries only
├── tests/support/                  # Fallback only: parallel test harness if native rollback unavailable
├── verification/                   # Conditional (E2E only): feature-map.json + verify-cli.*
└── .github/CODEOWNERS              # Or CI diff guard / harness write-deny rules for solo repos
```

#### Option A2: Greenfield Lite (`entry-points -> features/<id> -> core`)

```text
repo-root/
├── AGENTS.md                       # From ./templates/AGENTS.md.tmpl (Lite paths)
├── agents/rules/                   # testing-anti-patterns.md, logging-and-secrets.md, [database-*.md]
├── src/
│   ├── entry-points/               # HTTP routes, CLI commands, or UI views
│   ├── features/<feature-id>/      # Public entry (index.* or public/*) + internal/ (private implementation)
│   ├── core/                       # Wrapped external SDKs, DB client, logging/ wrapper, shared helpers
│   └── contracts/                  # Conditional: shared DTOs across runtime boundaries only
├── tests/support/                  # Fallback only
└── verification/                   # Conditional (E2E only)
```

#### Option B: Brownfield (Existing Framework Adaptation)

Preserve native framework roots without moving legacy files. Place `core/` at `repo-root/core/` (configured in autoload paths if needed, e.g., Rails `autoload_paths`), and place new `features/<feature-id>/` outside routing folders (e.g., `src/features/` beside Next.js `src/app/`, or `app/features/` / Packwerk packs in Rails). Map existing routes/controllers to `entry-points/` in linter configs without creating redundant directories.

### Step 3: Configure Static Guardrails (Code + Tests)

1. **Dependency & Feature Encapsulation Rules (`->` = may import from):**
   - **Greenfield Standard:** Forbid `domain/` -> (`application/`, `adapters/`, `infrastructure/`, external packages); forbid `application/` -> (`adapters/`, `infrastructure/`); forbid `adapters/` -> `infrastructure/` (wire via DI in `infrastructure/`).
   - **Greenfield Lite:** Forbid `core/` -> (`features/`, `entry-points/`); forbid `features/` -> `entry-points/`.
   - **Brownfield:** Forbid `core/` -> (`<existing-root>/`, `features/`); isolate new features from legacy internals via thin adapters.
   - **Contracts (`contracts/` when present):** Zero imports from `features/`, `application/`, `adapters/`, `infrastructure/`, or `entry-points/`.
   - **All Modes (Encapsulation):** Block cross-feature and test imports into `*/internal/*` (or private submodules); allow imports only via `index.*` or `public/*`.
   - **Per-Ecosystem Visibility & Tools:** JS/TS (`index.ts` or `public/*` + `internal/`, via ESLint `eslint-plugin-boundaries`/`no-restricted-imports` or `dependency-cruiser`; note Biome/Oxlint lack full architectural boundary graphs), Python (`__init__.py` + `_internal/`, via `import-linter`), Ruby/Rails (Packwerk `package.yml` + `app/public/` or RuboCop), Rust (`mod.rs`/`lib.rs` `pub` vs private modules + workspace crates), .NET (`internal` types + NetArchTest/ArchUnitNET).
2. **Test Anti-Pattern Lints (Calibrated to Standard Ecosystem Rules):**
   Configure installed linters in `tests/` and `**/*.{test,spec}.*` for the statically checkable rules, separating hard blocks from warnings and review checks:
   - **Anti-Pattern 1 (Private Internal Imports):** Block importing `*/internal/*` in tests via import-restriction lints; behavioral tautologies remain a code-review check.
   - **Anti-Pattern 2 (Excessive Mocking):** Warn or restrict module mocks (`vi.mock`, `jest.mock`, `unittest.mock.patch`, `allow_any_instance_of`) via `no-restricted-syntax` / linter rules where supported, allowing mocks on external I/O boundaries; spy-only assertions without state verification are flagged by warning or review.
   - **Anti-Pattern 3 (Hollow Assertions):** Block bare existence/exception assertions (`toBeDefined`, bare `toThrow`, Ruff `PT011`/`PT012`, `RSpec/UnspecifiedException`) via `vitest`/`jest` `no-restricted-matchers` or Ruff/RuboCop rules.
   - **Anti-Pattern 5 (Copy-Paste Bloat):** Enforce assertion caps (`vitest/max-expects`, `jest/max-expects`, `RSpec/MultipleExpectations`) and, where the linter supports AST callback scoping, test-block length caps (avoid flagging `describe` blocks).
   - **Ecosystem Gaps:** Biome, Oxlint, Clippy, and default Roslyn analyzers do not cover all test-anti-pattern AST checks out of the box; document any unlinted items for code review rather than authoring custom plugins.
3. **Acceptance Criteria Traceability (Anti-Pattern 4: Happy-Path Bias):**
   Require feature tests to cover boundary/failure cases (empty inputs, unauthorized access, numeric/date edges) traced to `SPEC.md` (Goal, Non-goals, Acceptance Criteria, Boundary Cases—optional) or issue/PR acceptance criteria. Optionally pair with `spec-author` and `code-review-gate`.
4. **Parallel Test Isolation:**
   Prefer framework-native DB transaction rollbacks, Pytest fixtures, or per-worker DB schemas first. Use [test-support.ts.tmpl](./templates/test-support.ts.tmpl) only as a fallback; its 3 primitives are `createTestRun` (`t-<worker>-<test>` prefix, `@example.invalid` emails), `CleanupRegistry` (LIFO `flush()` raising `AggregateError`), and `assertSafeTestDatabase` (failing closed on `NODE_ENV`/`RAILS_ENV`/`VERCEL_ENV`/`APP_ENV`/`DEPLOY_ENV` protected values and non-local `DATABASE_URL` hosts unless `_test`-suffixed or `ALLOW_REMOTE_TEST_DB=1`).
5. **Restricted APIs:** Restrict raw `console.log`/`print`, direct SQL/ORM calls outside adapters/core, direct FS/network I/O in domain/application/features, and raw timers; configure lint messages to name the `infrastructure/` or `core/` wrapper.
6. **Anti-Suppression Rules:** Ban file-level suppressions (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `# type: ignore`, `# noqa`, `# rubocop:disable`, `#[allow(...)]`, `#pragma warning disable`) everywhere via `@eslint-community/eslint-plugin-eslint-comments`, Ruff/RuboCop/Clippy rules, or CI grep checks. Allow rule-scoped inline suppressions with a justification comment only on external-SDK interop or generated files.
7. **Ratchet Baseline (Brownfield):** Generate out-of-band baselines where supported (`rubocop --auto-gen-config`, `import-linter`, or CI diff-scoped lint checks on `git diff`) so newly introduced violations on enabled static/boundary rules fail without blocking pre-existing debt (never append new errors to baseline files).

### Step 4: Generate Modular LLM Rules (`AGENTS.md` & `agents/rules/`)

Replace all `` `<placeholder>` `` paths/commands with actual repository paths:

1. **`AGENTS.md`:** Instantiate [AGENTS.md.tmpl](./templates/AGENTS.md.tmpl) (<100 lines) with the directory map, active `agents/rules/` index, optional `SPEC.md` workflow, single verification command, Three-Strike Rule, and a pointer to the first implemented feature as reference.
2. **`agents/rules/`:**
   - Instantiate [testing-rules.md](./templates/testing-rules.md) as `agents/rules/testing-anti-patterns.md` adapted to the repo's test framework (noting `adapters/outbound/` maps to external I/O boundaries in Lite/Brownfield).
   - Instantiate [logging-and-secrets-rules.md](./templates/logging-and-secrets-rules.md) as `agents/rules/logging-and-secrets.md`. Ensure an `infrastructure/logging/` or `core/logging/` wrapper exists (create a minimal structured wrapper if absent), check `.gitignore` excludes `.env*`/keys, and note Lite/Brownfield `core/logging` paths.
   - If relational DB/migrations exist, instantiate [database-rules.md](./templates/database-rules.md) as `agents/rules/database-migrations-and-constraints.md` (noting `domain / application` maps to `features/` in Lite/Brownfield).

### Step 5: Configure Verification Command, Anti-Tampering & Canary Check

1. **Default Verification Command (Native Task Runner):** Wrap static checks, unit/integration tests, and optional smoke checks into one native command (`npm run verify`, `make verify`, `pytest && ruff check`, `cargo test && cargo clippy`).
2. **Conditional E2E Verification Harness (`verification/`):** Add [feature-map.json](./templates/feature-map.json) and adapt [verify-cli.mjs](./templates/verify-cli.mjs) (or a native equivalent) **only when E2E/browser verification is configured**:
   - In `feature-map.json`, populate `runtime` (`startCommand`, `healthCheck`, `isolationMode`), `defaultPerformanceBudget` (`maxStartupMs`, `maxActionLatencyMs`, `maxFrameRenderMs`), and `features[]` (`id`, `summary`, `entryPoint`, `selectors`—use UI CSS/test-id selectors for web apps or command/route identifiers for CLI/API repos, `flows`, `invariants`, optional `performanceBudget`).
   - Run `verify-cli.mjs` from the repository root (`process.cwd()` resolves `verification/feature-map.json`), passing `VERIFY_TYPECHECK_CMD`, `VERIFY_LINT_CMD`, `VERIFY_TEST_CMD`, `VERIFY_E2E_CMD`, optional `VERIFY_FAIL_FAST=1`, and `VERIFY_STEP_TIMEOUT_MS` (default `300000` ms). Emits `{ status, totalDurationMs, timestamp, checks[] }`.
   - When E2E verification is enabled, note `node verification/verify-cli.mjs --help` in `AGENTS.md` (Step 3.4) so agents inspect CLI flags and `VERIFY_*_CMD` options before invoking it.
3. **Anti-Tampering:**
   - **Team / PR repos:** Add `.github/CODEOWNERS` and a CI diff check (`git diff --name-only origin/main...HEAD`) blocking unapproved edits to linter configs, `agents/rules/`, `verification/`, `.githooks/`, and `CODEOWNERS`.
   - **Solo / local repos:** Configure agent-harness write-`deny` rules on guardrail paths (`agents/rules/**`, `verification/**`, linter configs, `.githooks/**`). If pairing with `.githooks/pre-commit`, run `git config core.hooksPath .githooks` and check `git diff --cached --name-only`.
4. **Canary Verification Check:** Before finalizing, test one intentional violation (e.g., a temporary `*/internal/*` or cross-layer import) to confirm the configured linter/boundary check fails as expected, then revert the test edit and run the verification command to confirm green status.

## Output Checklist

1. **Discovery Summary (`Step 1 Gate`):** Mode, stack/DB/test/E2E context, reused tools, proposed additions, planned files — wait for confirmation.
2. **Directory & Migration Plan:** Exact paths adapted to the repository.
3. **Guardrail & Rule Files:** Linter/boundary configs, `AGENTS.md`, active `agents/rules/*.md` files, logging wrapper + `.gitignore` check, conditional `tests/support/` or `verification/`, and anti-tampering rules/hooks.
4. **Verification & Canary Check:** Single verification command output and confirmation that an intentional boundary/lint violation is caught.
