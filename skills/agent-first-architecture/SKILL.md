---
description: Use when bootstrapping greenfield Clean Architecture or hardening brownfield repos with dependency boundaries, test-quality lints, AGENTS.md, and verification. 新規・既存リポジトリのガードレール構築時に使用。
metadata:
    author: custom
    github-path: skills/agent-first-architecture
    github-ref: refs/heads/main
    github-repo: https://github.com/tiohsa/skills
    github-repo-id: "1135020249"
    github-tree-sha: de2082f5f03037cfd1225d8693a47a4164a4089e
    tags:
        - architecture
        - clean-architecture
        - guardrails
        - linting
        - testing
        - verification
        - agents-md
    version: 2.5.1
name: agent-first-architecture
---
# Agent-First Architecture & Guardrail Generator

## Purpose

Bootstrap or harden greenfield and brownfield repositories so guardrail-compliant changes become the default path enforced by directory boundaries, standard linters, modular LLM rules, and a single verification command.

## Prerequisites

- Read access to the repository root, manifest files (`package.json`, `pyproject.toml`, `Gemfile`, `Cargo.toml`, `*.csproj`), and existing linter/test configs.
- Explicit user confirmation at the Step 1 Gate before editing files or running package installation commands.

## When to Use

- Bootstrapping a greenfield repository with Clean Architecture or feature-sliced boundaries, static guardrails, modular rules, and verification commands.
- Retrofitting a brownfield repository with architectural boundaries, ratchet-mode lint rules, modular `AGENTS.md` / `agents/rules/`, and verification while preserving existing framework directories.
- Configuring a user-specified stack/toolset or auto-detecting guardrails for the current repository.

## Non-Goals

- Performing automated legacy code rewrites or moving existing brownfield framework files.
- Authoring custom AST linter plugins where standard ecosystem rules do not exist.
- Provisioning CI/CD runners, cloud infrastructure, or replacing SAST/DAST security scanners.
- Forcing a custom Node.js verification wrapper when the repository's native task runner suffices.

## Core Principles

1. **Discover and Reuse Before Adding:** Inspect the repository first and reuse installed linters, type checkers, test runners, and task runners. Propose new tools only when a required capability is absent.
2. **Inverted Trust Pyramid (Strongest Determinism First):**
   - **Layer 1 - Directory & API Boundaries:** Strict dependency direction (`->` means "may import from"), feature colocation, public entry points (`index.*` or `public/*`), and `infrastructure/` or `core/` wrappers for external SDKs and I/O drivers.
   - **Layer 2 - Static Analysis & CI Gates:** Dependency-direction checks, restricted-API lints with replacement hints, standard test-quality lints, and file-level suppression bans.
   - **Layer 3 - Unified Verification Command:** Single repository verification command (defaulting to the native task runner; adding `verification/feature-map.json` + `verify-cli` conditionally for E2E/browser checks).
   - **Layer 4 - Modular Prose Rules:** Minimal `AGENTS.md` (<100 lines) indexing non-lintable rules in `agents/rules/`.
3. **Greenfield (Standard / Lite) & Brownfield-Safe Ratcheting:** Use 4-layer Clean Architecture (`infrastructure -> adapters -> application -> domain`) for multi-adapter/multi-context greenfield repos, feature-sliced layout (`entry-points -> features/<id> -> core`) for Lite, and baseline/ratchet mode for brownfield repos without moving legacy framework roots.
4. **File-Level Anti-Suppression & Intent Comments:** Ban file-level suppression directives (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `# type: ignore`, `# noqa`, `# rubocop:disable`, `#[allow(...)]`, `#pragma warning disable`) everywhere. Allow rule-scoped inline suppressions with a justification comment only on external-SDK interop or generated files.
5. **Calibrated Test Quality & Traceability:** Block statically detectable test proxies (such as `*/internal/*` imports and bare assertions) via standard linters, and enforce boundary-case coverage via acceptance-criteria traceability (`SPEC.md` or issue/PR) and review.

## Language & Execution Boundaries

- **Output Language:** Match the user's input language for explanations, Discovery Summaries, and newly generated rule docs (`AGENTS.md`, `agents/rules/*.md`), unless the repo already uses another primary documentation language.
- **Package Installation Boundary:** Never run package installation commands (`npm install`, `pip install`, `bundle add`, `cargo add`, etc.) without explicit user approval.

## Reference & Bundled Templates

Consult [references/blueprints-and-toolchains.md](./references/blueprints-and-toolchains.md) for full directory tree blueprints, per-ecosystem tool/lint mappings, and the complete template catalog under `./assets/templates/`:

- [AGENTS.md.tmpl](./assets/templates/AGENTS.md.tmpl), [rule-template.md](./assets/templates/rule-template.md), [testing-rules.md](./assets/templates/testing-rules.md), [database-rules.md](./assets/templates/database-rules.md), [logging-and-secrets-rules.md](./assets/templates/logging-and-secrets-rules.md)
- [test-support.ts.tmpl](./assets/templates/test-support.ts.tmpl) (fallback parallel test isolation), [feature-map.json](./assets/templates/feature-map.json), [verify-cli.mjs](./assets/templates/verify-cli.mjs) (conditional E2E harness)

## Instructions

### Step 1: Repository & Toolchain Discovery (Mandatory First Step)

Scan the repository root and manifest files before proposing or generating any files:

1. **Detect Mode:**
   - **Greenfield Standard (Option A1):** Empty/minimal repo with >= 2 bounded contexts or >= 2 external/inbound adapters -> 4-layer Clean Architecture.
   - **Greenfield Lite (Option A2):** Empty/minimal repo with 1 bounded context, CLI tool, or single-adapter CRUD service -> feature-sliced layout.
   - **Brownfield (Option B):** Existing domain/product source code -> preserve framework roots and enable baseline/ratchet mode.
2. **Detect Stack, Capabilities & Installed Tools:** Inspect manifests for installed linters, type checkers, test/E2E runners, relational DB/migrations (triggers `database-rules.md`), and concurrent integration tests lacking rollback isolation (triggers `test-support.ts.tmpl`). Honor user-specified stacks/tools first.
3. **Gap Analysis & Step 1 Gate:** Map guardrails to installed tools first and propose minimal additions only for gaps. Present the Discovery Summary and **wait for user confirmation** before editing files or installing packages:

```markdown
### Discovery Summary (Step 1 Gate)
- **Selected Mode:** <Greenfield Standard | Greenfield Lite | Brownfield Ratchet> (reason)
- **Detected Stack & Context:** <language, framework, DB/migrations: yes/no, concurrent integration/DB tests: yes/no, E2E runner: yes/no>
- **Reused Tools:** <already-installed linters, type checkers, test/E2E runners>
- **Proposed Additions (Approval Required):** <tool + purpose + install command, or "None">
- **Planned Guardrail Files:** <AGENTS.md, agents/rules/*, tests/support/* (if fallback), verification/* (if E2E), anti-tampering guard>
- **Confirmation:** Reply to approve (and specify whether to run package install commands or only output them).
```

### Step 2: Generate Directory & Boundary Blueprint

Apply the matching blueprint from [references/blueprints-and-toolchains.md](./references/blueprints-and-toolchains.md). Omit `contracts/` unless multiple runtimes share schemas, omit `verification/` unless E2E is configured, and do not generate dummy `src/` directories or prose rules that duplicate linter checks.

### Step 3: Configure Static Guardrails (Code + Tests)

1. **Dependency & Feature Encapsulation (`->` = may import from):** Enforce inward-only imports per mode (`domain` has zero external imports; `core` never imports `features/` or `entry-points/`; `contracts/` never imports implementation layers) and block cross-feature/test imports into `*/internal/*` (or `_internal/`) via public `index.*` / `public/*` / `__init__.py` entry points.
2. **Test Anti-Pattern Lints:** Configure standard ecosystem rules (details in [references/blueprints-and-toolchains.md](./references/blueprints-and-toolchains.md)) for private internal imports, excessive mocking, hollow assertions (`toBeDefined`, bare `toThrow`, `PT011`/`PT012`, `RSpec/UnspecifiedException`), and copy-paste bloat (`max-expects`, scoped test-block length). Document ecosystem gaps for code review.
3. **Acceptance Criteria Traceability & Parallel Isolation:** Require tests to trace boundary/failure cases to `SPEC.md` or issue/PR acceptance criteria. Prefer native DB transaction rollbacks or per-worker schemas; use [test-support.ts.tmpl](./assets/templates/test-support.ts.tmpl) only as a fallback.
4. **Restricted APIs, Anti-Suppression & Ratchet Baseline:** Restrict raw `console.log`/`print`, direct SQL/ORM outside adapters/core, direct FS/network I/O in domain/features, and raw timers (pointing lint errors to `infrastructure/` or `core/` wrappers). Ban file-level suppressions everywhere, and use out-of-band baselines or diff-scoped CI checks for brownfield debt.

### Step 4: Generate Modular LLM Rules (`AGENTS.md` & `agents/rules/`)

Instantiate templates from `./assets/templates/` with all `` `<placeholder>` `` paths/commands resolved:
- `AGENTS.md` from [AGENTS.md.tmpl](./assets/templates/AGENTS.md.tmpl) (<100 lines: directory map, rule index, optional `SPEC.md` workflow, single verification command, Three-Strike Rule).
- `agents/rules/testing-anti-patterns.md` from [testing-rules.md](./assets/templates/testing-rules.md) adapted to the repo's test framework.
- `agents/rules/logging-and-secrets.md` from [logging-and-secrets-rules.md](./assets/templates/logging-and-secrets-rules.md) (ensure `infrastructure/logging/` or `core/logging/` wrapper exists and `.gitignore` excludes `.env*`/keys).
- `agents/rules/database-migrations-and-constraints.md` from [database-rules.md](./assets/templates/database-rules.md) if relational DB/migrations exist.

### Step 5: Configure Verification Command, Anti-Tampering & Canary Check

1. **Default Verification Command:** Wrap static checks, unit/integration tests, and optional smoke checks into one native command (`npm run verify`, `make verify`, `pytest && ruff check`, `cargo test && cargo clippy`).
2. **Conditional E2E Harness (`verification/`):** Add [feature-map.json](./assets/templates/feature-map.json) and [verify-cli.mjs](./assets/templates/verify-cli.mjs) only when E2E is configured (`VERIFY_*_CMD`, `VERIFY_FAIL_FAST=1`, `VERIFY_STEP_TIMEOUT_MS`), and note `node verification/verify-cli.mjs --help` in `AGENTS.md`.
3. **Anti-Tampering:** Add `.github/CODEOWNERS` + CI diff guard on guardrail paths for team repos, or agent-harness write-`deny` rules (optionally paired with `.githooks/pre-commit`) for solo repos.
4. **Canary Check:** Test one intentional boundary/internal-import violation to confirm the linter fails, revert it, and run the verification command to confirm green status.

## Examples

```text
User: Use agent-first-architecture to set up guardrails and AGENTS.md for this TypeScript + Vitest repository.
Agent: Scans package.json, tsconfig.json, and src/, then outputs the Step 1 Discovery Summary (Brownfield Ratchet, reused Vitest/tsc, proposed dependency-cruiser/ESLint boundary rules, planned AGENTS.md + agents/rules/) and waits for user approval before writing files or installing packages.
```

## Limitations

- **Tool Parity Varies:** JS/TS (ESLint), Python (Ruff + `import-linter`), and Ruby (RuboCop + Packwerk) provide stronger test-lint coverage than Biome, Oxlint, Rust, or .NET; non-static heuristics fall back to code review.
- **Native First:** Prefer native task runners (`package.json`, `Makefile`) and framework DB transaction rollbacks over bundled JS/TS templates outside E2E-enabled or non-transactional setups.
- **Solo Anti-Tampering:** Local Git hooks can be bypassed by shell commands; solo repos rely on agent-harness write-`deny` rules on guardrail paths.

## Troubleshooting

| Symptom | Cause | Solution |
| --- | --- | --- |
| Brownfield linter fails on legacy files | Strict boundary/test rules applied to existing debt | Generate an out-of-band baseline or scope CI checks to `git diff` while enforcing strict rules on new `features/` |
| Linter lacks test anti-pattern AST checks | Using Biome, Oxlint, Clippy, or default Roslyn analyzers | Enforce available import/suppression rules statically and document unlinted items in `agents/rules/` for code review |
| Canary violation passes undetected | Boundary rule pattern does not match `*/internal/*` or layer paths | Verify glob/regex paths in linter/dependency-cruiser config and re-run the canary check |
