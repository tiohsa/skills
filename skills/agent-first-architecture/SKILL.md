---
description: Bootstrap Clean Architecture or harden brownfield repos with boundaries, lints, optional ast-grep, AGENTS.md, and verification. ガードレール構築時に使用。
metadata:
    author: custom
    github-path: skills/agent-first-architecture
    github-ref: refs/heads/main
    github-repo: https://github.com/tiohsa/skills
    github-repo-id: "1135020249"
    github-tree-sha: 1434d716973366353e2180ff14e4f1bfcb1444ab
    tags:
        - architecture
        - clean-architecture
        - guardrails
        - linting
        - ast-grep
        - testing
        - verification
        - agents-md
    version: 2.7.0
name: agent-first-architecture
---
# Agent-First Architecture & Guardrail Generator

## Purpose

Bootstrap or harden greenfield and brownfield repositories so guardrail-compliant changes are enforced by directory boundaries, standard linters (with tested declarative `ast-grep` rules for ecosystem AST gaps), modular LLM rules, and a single verification command.

## Prerequisites

- Read access to repo root, manifests (`package.json`, `pyproject.toml`, `Gemfile`, `Cargo.toml`, `*.csproj`), and linter/test configs.
- Explicit user confirmation at the Step 1 Gate before editing files or installing packages.

## When to Use

- Bootstrapping greenfield repos with Clean Architecture or feature-sliced boundaries, static guardrails, modular rules, and verification.
- Hardening brownfield repos with boundary checks, ratchet-mode lints, modular `AGENTS.md` / `agents/rules/`, and verification without moving framework roots.
- Auto-detecting or configuring guardrails for a specified stack/toolset.

## Non-Goals

- Rewriting legacy code or moving existing brownfield framework files.
- Authoring custom language-specific AST linter plugins (use declarative `ast-grep` YAML rules instead).
- Replacing type checkers or dependency-graph tools (`dependency-cruiser`, `import-linter`, `Packwerk`, `ArchUnit`) with `ast-grep`.
- Provisioning CI/CD runners, cloud infra, or replacing SAST/DAST scanners.
- Forcing a custom Node.js wrapper when the native task runner suffices.

## Core Principles

1. **Discover and Reuse Before Adding:** Inspect existing linters, type checkers, test runners, and task runners first. Propose new tools (including `ast-grep`, dev-dependency pinned where supported) only for missing capabilities.
2. **Inverted Trust Pyramid:**
   - **Layer 1 - Directory & API Boundaries:** Inward-only imports (`->` = may import from), feature colocation, public entry points (`index.*` / `public/*`), and `infrastructure/` or `core/` SDK/I/O wrappers.
   - **Layer 2 - Static Analysis & CI Gates:** Dependency-direction checks, restricted-API and test-quality lints, file-level suppression bans, and conditional `ast-grep` YAML rules (`rules/` + `rule-tests/`).
   - **Layer 3 - Unified Verification:** One native verification command (`verification/feature-map.json` + `verify-cli` only for E2E).
   - **Layer 4 - Modular Prose Rules:** Minimal `AGENTS.md` (<100 lines) indexing non-lintable rules in `agents/rules/`.
3. **Greenfield & Brownfield Modes:** 4-layer Clean Architecture (`infrastructure -> adapters -> application -> domain`) for multi-adapter/context greenfield repos, feature-sliced (`entry-points -> features/<id> -> core`) for Lite, and baseline/ratchet mode for brownfield repos.
4. **Anti-Suppression & Intent Comments:** Ban file-level suppression directives (`eslint-disable`, `@ts-ignore`, `# noqa`, `#[allow(...)]`, etc.) everywhere. Allow rule-scoped inline suppressions with a reason comment only on external-SDK interop or generated files.
5. **Calibrated Test Quality & Traceability:** Block statically detectable test proxies (`*/internal/*` imports, bare assertions) via linters/`ast-grep`; enforce boundary-case coverage via acceptance-criteria traceability (`SPEC.md` or issue/PR) and review.

## Language & Execution Boundaries

- **Output Language:** Match the user's input language for explanations, Discovery Summaries, and new rule docs (`AGENTS.md`, `agents/rules/*.md`), unless the repo uses another primary documentation language.
- **Package Installation Boundary:** Never run package installation commands (`npm install`, `pip install`, `bundle add`, `cargo add`, `brew install`, etc.) without explicit user approval.

## Reference & Bundled Templates

Consult [references/blueprints-and-toolchains.md](./references/blueprints-and-toolchains.md) for blueprints, ecosystem tool mappings, `ast-grep` authoring notes, and templates under `./assets/templates/`:

- [AGENTS.md.tmpl](./assets/templates/AGENTS.md.tmpl), [testing-rules.md](./assets/templates/testing-rules.md), [database-rules.md](./assets/templates/database-rules.md), [logging-and-secrets-rules.md](./assets/templates/logging-and-secrets-rules.md), [rule-template.md](./assets/templates/rule-template.md) (skill-side authoring template only; do not copy unused)
- [sgconfig.yml](./assets/templates/sgconfig.yml), [ast-grep-rule.yml.tmpl](./assets/templates/ast-grep-rule.yml.tmpl), [ast-grep-rule-test.yml.tmpl](./assets/templates/ast-grep-rule-test.yml.tmpl) (conditional AST gap-filler / Three-Strike rules & tests)
- Conditional E2E `ast-grep` rules & tests: [no-wait-for-timeout.yml](./assets/templates/e2e-rules/no-wait-for-timeout.yml), [no-xpath-selector.yml](./assets/templates/e2e-rules/no-xpath-selector.yml), [no-hollow-assertion.yml](./assets/templates/e2e-rules/no-hollow-assertion.yml) paired with [no-wait-for-timeout-test.yml](./assets/templates/e2e-rule-tests/no-wait-for-timeout-test.yml), [no-xpath-selector-test.yml](./assets/templates/e2e-rule-tests/no-xpath-selector-test.yml), [no-hollow-assertion-test.yml](./assets/templates/e2e-rule-tests/no-hollow-assertion-test.yml)
- [check-test-guardrails.mjs](./assets/templates/check-test-guardrails.mjs) (dependency-free pre-write hook / pre-commit fallback checker)
- [test-support.ts.tmpl](./assets/templates/test-support.ts.tmpl) (fallback test isolation), [feature-map.json](./assets/templates/feature-map.json), [verify-cli.mjs](./assets/templates/verify-cli.mjs) (conditional E2E harness)

## Instructions

### Step 1: Repository & Toolchain Discovery (Mandatory First Step)

Scan the repo root and manifests before proposing or generating files:

1. **Detect Mode:**
   - **Greenfield Standard (A1):** Empty/minimal repo with >= 2 bounded contexts or >= 2 external/inbound adapters -> 4-layer Clean Architecture.
   - **Greenfield Lite (A2):** Empty/minimal repo with 1 context, CLI, or single-adapter CRUD -> feature-sliced layout.
   - **Brownfield (B):** Existing product source -> preserve framework roots and enable baseline/ratchet mode.
2. **Detect Stack & Tools:** Check manifests for linters, type checkers, test/E2E runners, `ast-grep` (`sgconfig.yml` or `@ast-grep/cli`), DB/migrations (triggers `database-rules.md`), and concurrent DB tests lacking rollback isolation (triggers `test-support.ts.tmpl`). Honor user-specified stacks first.
3. **Gap Analysis & Step 1 Gate:** Map guardrails to installed tools first and propose minimal additions only for gaps (propose `ast-grep` when Biome, Oxlint, Clippy, default Roslyn, or polyglot monorepos lack single-file AST checks; pin `@ast-grep/cli` in JS/TS `devDependencies`). Present the Discovery Summary and **wait for user confirmation**:

```markdown
### Discovery Summary (Step 1 Gate)
- **Selected Mode:** <Greenfield Standard | Greenfield Lite | Brownfield Ratchet> (reason)
- **Detected Stack & Context:** <language, framework, DB/migrations: yes/no, concurrent DB tests: yes/no, E2E: yes/no>
- **Reused Tools:** <installed linters, type checkers, test/E2E runners>
- **Proposed Additions (Approval Required):** <tool + purpose + install command, or "None">
- **Planned Guardrail Files:** <AGENTS.md, agents/rules/*, sgconfig.yml/rules/* (if ast-grep), tests/support/* (if fallback), verification/* (if E2E), anti-tampering guard>
- **Confirmation:** Reply to approve (and state whether to run installs or output commands only).
```

### Step 2: Generate Directory & Boundary Blueprint

Apply the matching blueprint from [references/blueprints-and-toolchains.md](./references/blueprints-and-toolchains.md). Omit `contracts/` unless multiple runtimes share schemas, omit `verification/` unless E2E is configured, omit `sgconfig.yml` / `rules/` / `rule-tests/` unless `ast-grep` is enabled, and avoid dummy `src/` dirs or prose rules duplicating linters.

### Step 3: Configure Static Guardrails (Code + Tests)

1. **Dependency & Feature Encapsulation:** Enforce inward-only imports (`domain` has zero external imports; `core` never imports `features/` or `entry-points/`; `contracts/` never imports implementation layers) and block external imports into `*/internal/*` (or `_internal/`) via public entry points using graph-aware tools (`dependency-cruiser`, `import-linter`, `Packwerk`, `ArchUnit`).
2. **Test Anti-Pattern Lints:** Configure ecosystem rules (see [references/blueprints-and-toolchains.md](./references/blueprints-and-toolchains.md)) for private internal imports, excessive mocking, hollow assertions (`toBeDefined`, bare `toThrow`, `PT011`/`PT012`, `RSpec/UnspecifiedException`), and copy-paste bloat (`max-expects`, scoped test-block length).
3. **Conditional `ast-grep` Rules & Tests:** When `ast-grep` is approved, instantiate [sgconfig.yml](./assets/templates/sgconfig.yml), rules under `rules/` ([ast-grep-rule.yml.tmpl](./assets/templates/ast-grep-rule.yml.tmpl)), and `valid`/`invalid` tests under `rule-tests/` ([ast-grep-rule-test.yml.tmpl](./assets/templates/ast-grep-rule-test.yml.tmpl)) for single-file syntax gaps only (set `stopBy: end` on relational rules; match suppressions via `kind: comment` + `regex:`; do not duplicate ESLint/Ruff/RuboCop checks). When `E2E: yes` and `ast-grep` is enabled, also instantiate `assets/templates/e2e-rules/*.yml` and `assets/templates/e2e-rule-tests/*.yml` into the repo's `rules/` and `rule-tests/`. If declined, note unlinted gaps in `agents/rules/`.
4. **Traceability & Isolation:** Trace boundary/failure tests to `SPEC.md` or issue/PR acceptance criteria. Prefer native DB transaction rollbacks or per-worker schemas; use [test-support.ts.tmpl](./assets/templates/test-support.ts.tmpl) only as fallback.
5. **Restricted APIs, Anti-Suppression & Ratchet:** Restrict raw `console.log`/`print`, direct SQL/ORM outside adapters/core, direct FS/network I/O in domain/features, and raw timers (pointing to `infrastructure/` or `core/` wrappers). Ban file-level suppressions; use baselines or diff-scoped CI for brownfield debt.

### Step 4: Generate Modular LLM Rules (`AGENTS.md` & `agents/rules/`)

Instantiate templates from `./assets/templates/` with all <placeholder> paths/commands resolved (in Brownfield repos with an existing `AGENTS.md` or `agents/rules/`, preserve project-specific rules and merge into the <100-line index rather than overwriting):
- `AGENTS.md` from [AGENTS.md.tmpl](./assets/templates/AGENTS.md.tmpl) (<100 lines: directory map, rule index, optional `SPEC.md` workflow, optional `ast-grep run`/`scan` guidance when enabled, single verify command, Three-Strike Rule).
- `agents/rules/testing-anti-patterns.md` from [testing-rules.md](./assets/templates/testing-rules.md) adapted to the test framework (trim statically enforced items).
- `agents/rules/logging-and-secrets.md` from [logging-and-secrets-rules.md](./assets/templates/logging-and-secrets-rules.md) (ensure logging wrapper exists and `.gitignore` excludes `.env*`/keys).
- `agents/rules/database-migrations-and-constraints.md` from [database-rules.md](./assets/templates/database-rules.md) if relational DB/migrations exist.

### Step 5: Configure Verification Command, Anti-Tampering & Canary Check

1. **Default Verification Command:** Combine static checks (including `ast-grep test && ast-grep scan` if enabled), unit/integration tests, and optional smoke checks into one native command (`npm run verify`, `make verify`, `pytest && ruff check`, `cargo test && cargo clippy`).
2. **Conditional E2E Harness (`verification/`):** Add [feature-map.json](./assets/templates/feature-map.json) and [verify-cli.mjs](./assets/templates/verify-cli.mjs) only when E2E is configured (`VERIFY_*_CMD`, `VERIFY_FAIL_FAST=1`, `VERIFY_STEP_TIMEOUT_MS`), and document `node verification/verify-cli.mjs --help` in `AGENTS.md`.
3. **Anti-Tampering:** Add `.github/CODEOWNERS` + CI diff guard on guardrail paths (including `sgconfig.yml`, `rules/`, `rule-tests/` if `ast-grep` is enabled) for team repos, or agent-harness write-`deny` rules (optionally with `.githooks/pre-commit`) for solo repos. In agent environments supporting pre-write hooks or via `.githooks/pre-commit`, register [check-test-guardrails.mjs](./assets/templates/check-test-guardrails.mjs) alongside `ast-grep test && ast-grep scan` for two-layer defense-in-depth.
4. **Canary Check:** Confirm `ast-grep test` passes (if enabled), test one intentional boundary/internal-import violation (and one `ast-grep` violation if enabled) to confirm failure, revert it, and run the verification command to confirm green status. When E2E is enabled, also introduce one intentional E2E violation (e.g., `waitForTimeout` or an XPath selector) to confirm it is blocked, then revert it and confirm green status. If package installation was skipped at Step 1 Gate, skip checks requiring uninstalled tools and output the exact install and canary commands for the user to run.

## Examples

```text
User: Use agent-first-architecture to set up guardrails and AGENTS.md for this TypeScript + Biome + Vitest repository.
Agent: Scans manifests/src, outputs the Step 1 Discovery Summary (Brownfield Ratchet, reused Biome/Vitest/tsc, proposed dependency-cruiser + @ast-grep/cli devDependency, planned AGENTS.md, agents/rules/, sgconfig.yml, rules/, rule-tests/), and waits for user approval before editing or installing.
```

## Limitations

- **Single-File AST (`ast-grep`):** Tree-sitter AST rules lack type resolution and cross-file graphs; always pair with type checkers and dependency-graph tools.
- **Review-Bound Semantics:** Acceptance-criteria coverage, tautologies, and boundary-value completeness rely on code review.
- **Native First:** Prefer native task runners and framework DB rollbacks over JS/TS templates outside E2E or non-transactional setups.
- **Solo Anti-Tampering:** Local Git hooks can be bypassed; solo repos rely on agent-harness write-`deny` rules.

## Troubleshooting

| Symptom | Cause | Solution |
| --- | --- | --- |
| Brownfield checks fail on legacy files | Strict rules hit existing debt | Use an out-of-band baseline or scope CI to `git diff` / `files:` globs while enforcing on new `features/` |
| Linter lacks test/API AST checks | Biome, Oxlint, Clippy, or default Roslyn | Propose `ast-grep` at Step 1 Gate (`rules/*.yml` + `rule-tests/*.yml`); fall back to `agents/rules/` checklists only if declined |
| Canary violation passes undetected | Glob/pattern mismatch or missing `stopBy: end` / `kind: comment` | Check `dependency-cruiser` globs, inspect AST via `ast-grep run --pattern '...' --lang <lang> --debug-query=cst`, validate with `ast-grep test`, and re-run canary |
