# Architecture Blueprints, Toolchains & Template Catalog

Reference guide for `SKILL.md`. Instantiate bundled templates from `assets/templates/` on demand and replace all <placeholder> paths with actual repository paths.

## Bundled Templates (`../assets/templates/`)

- `assets/templates/AGENTS.md.tmpl` — Concise (<100 lines) repository entrypoint with directory map, rule index, optional `SPEC.md` workflow, test rules, and Three-Strike Rule.
- `assets/templates/rule-template.md` — Skill-side template for authoring additional modular rules (do not copy unused into target repos).
- `assets/templates/testing-rules.md` — Ready-to-instantiate rule doc (`agents/rules/testing-anti-patterns.md`) covering 5 AI test anti-patterns (with Incorrect/Correct examples for rules 1–3 and 5).
- `assets/templates/database-rules.md` — Optional rule doc (`agents/rules/database-migrations-and-constraints.md`) for repos with relational DBs/migrations; prescribes forward-only migrations, lock-safe constraints, and DB-vs-app boundaries.
- `assets/templates/logging-and-secrets-rules.md` — Recommended rule doc (`agents/rules/logging-and-secrets.md`) prescribing centralized logging wrappers and blocking secrets/PII in logs and agent context.
- `assets/templates/sgconfig.yml` — Conditional `ast-grep` project config (`ruleDirs: [rules]`, `testConfigs: [{ testDir: rule-tests }]`) generated only when filling linter AST gaps or supporting Three-Strike rule promotion.
- `assets/templates/ast-grep-rule.yml.tmpl` — Skill-side starter template for authoring declarative `ast-grep` YAML rules (do not copy unused into target repos).
- `assets/templates/ast-grep-rule-test.yml.tmpl` — Skill-side starter template for authoring `ast-grep test` YAML cases under `rule-tests/` (do not copy unused into target repos).
- `assets/templates/e2e-rules/*.yml` — Conditional `ast-grep` browser E2E rules (`no-wait-for-timeout`, `no-xpath-selector`, `no-hollow-assertion`) instantiated when `E2E: yes` and `ast-grep` is enabled.
- `assets/templates/e2e-rule-tests/*.yml` — Paired `valid`/`invalid` `ast-grep test` cases for `assets/templates/e2e-rules/*.yml`.
- `assets/templates/check-test-guardrails.mjs` — Dependency-free pre-write hook / pre-commit fallback checker blocking `waitForTimeout`, XPath selectors, `toBeDefined()`, and bare `toThrow()`.
- `assets/templates/test-support.ts.tmpl` — Fallback parallel test isolation harness (`tests/support/test-support.ts`, or ported) when native transactional/worker isolation is unavailable. Provides `createTestRun` (`t-<worker>-<test>` prefix, `@example.invalid` emails), `CleanupRegistry` (LIFO `flush()` raising `AggregateError`), and `assertSafeTestDatabase` (failing closed on protected `NODE_ENV`/`RAILS_ENV`/`VERCEL_ENV`/`APP_ENV`/`DEPLOY_ENV` values and non-local `DATABASE_URL` hosts unless `_test`-suffixed or `ALLOW_REMOTE_TEST_DB=1`).
- `assets/templates/feature-map.json` — Conditional E2E feature, selector, flow, invariant, and latency/frame budget registry.
- `assets/templates/verify-cli.mjs` — Conditional JSON-reporting verification wrapper for E2E setups (`--help` prints `VERIFY_*_CMD`, `VERIFY_FAIL_FAST=1`, and `VERIFY_STEP_TIMEOUT_MS`).

## Directory & Boundary Blueprints

Keep generated scaffolding minimal: omit `contracts/` unless multiple runtimes share schemas, omit `verification/` unless an E2E runner is configured, omit `sgconfig.yml` / `rules/` / `rule-tests/` unless `ast-grep` is enabled, and do not generate rule section-index files, rule-authoring templates, dummy example directories under `src/`, or prose rules that duplicate linter checks.

### Option A1: Greenfield Standard (`infrastructure -> adapters -> application -> domain`)

```text
repo-root/
├── AGENTS.md                       # From ./assets/templates/AGENTS.md.tmpl
├── agents/rules/
│   ├── testing-anti-patterns.md    # From ./assets/templates/testing-rules.md
│   ├── logging-and-secrets.md      # From ./assets/templates/logging-and-secrets-rules.md
│   └── database-migrations-and-constraints.md # If DB/migrations present
├── sgconfig.yml                    # Conditional (ast-grep enabled): ruleDirs + testConfigs
├── rules/                          # Conditional (ast-grep enabled): gap-filler & Three-Strike YAML rules
├── rule-tests/                     # Conditional (ast-grep enabled): valid/invalid unit tests for rules/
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

### Option A2: Greenfield Lite (`entry-points -> features/<id> -> core`)

```text
repo-root/
├── AGENTS.md                       # From ./assets/templates/AGENTS.md.tmpl (Lite paths)
├── agents/rules/                   # testing-anti-patterns.md, logging-and-secrets.md, [database-*.md]
├── sgconfig.yml                    # Conditional (ast-grep enabled): ruleDirs + testConfigs
├── rules/                          # Conditional (ast-grep enabled): gap-filler & Three-Strike YAML rules
├── rule-tests/                     # Conditional (ast-grep enabled): valid/invalid unit tests for rules/
├── src/
│   ├── entry-points/               # HTTP routes, CLI commands, or UI views
│   ├── features/<feature-id>/      # Public entry (index.* or public/*) + internal/ (private implementation)
│   ├── core/                       # Wrapped external SDKs, DB client, logging/ wrapper, shared helpers
│   └── contracts/                  # Conditional: shared DTOs across runtime boundaries only
├── tests/support/                  # Fallback only
└── verification/                   # Conditional (E2E only)
```

### Option B: Brownfield (Existing Framework Adaptation)

Preserve native framework roots without moving legacy files. Place `core/` at `repo-root/core/` (configured in autoload paths if needed, e.g., Rails `autoload_paths`), and place new `features/<feature-id>/` outside routing folders (e.g., `src/features/` beside Next.js `src/app/`, or `app/features/` / Packwerk packs in Rails). Map existing routes/controllers to `entry-points/` in linter configs without creating redundant directories.

## Stack Detection & Ecosystem Rules

- **JS / TS (`package.json`):** Biome, ESLint (`@eslint-community/eslint-plugin-eslint-comments`), Oxlint, `tsc`, `dependency-cruiser`, `eslint-plugin-vitest` / `eslint-plugin-jest` / `eslint-plugin-playwright`, Vitest, Jest, Playwright, Cypress. Encapsulation: `index.ts` or `public/*` + `internal/` via ESLint `eslint-plugin-boundaries`/`no-restricted-imports` or `dependency-cruiser` (note Biome/Oxlint lack full architectural boundary graphs).
- **Ruby / Rails (`Gemfile`):** RuboCop, `rubocop-rspec`, Packwerk, Brakeman, RSpec, Minitest, Capybara. Encapsulation: Packwerk `package.yml` + `app/public/` or RuboCop.
- **Python (`pyproject.toml`, `requirements*.txt`):** Ruff (`PT` rules), Flake8, Mypy, Pyright, `import-linter`, Pytest, Playwright. Encapsulation: `__init__.py` + `_internal/` via `import-linter`.
- **Rust (`Cargo.toml`):** Clippy, workspace crate boundaries, `cargo nextest` / `cargo test`. Encapsulation: `mod.rs`/`lib.rs` `pub` vs private modules + workspace crates.
- **.NET (`*.csproj`, `*.sln`):** `.editorconfig`, Roslyn analyzers, ArchUnitNET / NetArchTest, xUnit / NUnit. Encapsulation: `internal` types + NetArchTest/ArchUnitNET.
- **Unlisted Stacks & Monorepos:** Apply boundaries per workspace package (`apps/*`, `packages/*`); for Go/Java/Kotlin, use native package visibility (`internal/`) and standard linters (`golangci-lint`, Checkstyle/ArchUnit).
- **Cross-Language AST Gap-Filler (`ast-grep`):** Single-binary Tree-sitter AST scanner. For JS/TS repositories, prefer pinning `@ast-grep/cli` in `devDependencies` (e.g., `npm i -D @ast-grep/cli`, `pnpm add -D @ast-grep/cli`) over global installs so local and CI versions stay identical; for non-JS stacks, propose `brew install ast-grep`, `cargo install ast-grep --locked`, or `pip install ast-grep-cli` (pinned in dev requirements). Use conditionally to fill single-file AST gaps in Biome, Oxlint, Clippy, default Roslyn, or polyglot monorepos (hollow assertions, raw logging, file-level suppression bans) and as the promotion target for Three-Strike rules. Never use `ast-grep` to replace type checkers or dependency-graph tools (`dependency-cruiser`, `import-linter`, `Packwerk`, `ArchUnit`).

### `ast-grep` Rule Authoring Notes

- **Pair Every Rule with Unit Tests:** Save `valid` / `invalid` cases in `rule-tests/<rule-id>-test.yml` (from `ast-grep-rule-test.yml.tmpl`) and run `ast-grep test` alongside `ast-grep scan` so rule regressions fail deterministically.
- **Always Set `stopBy: end` on Relational Rules:** Whenever using `has`, `inside`, `follows`, or `precedes`, include `stopBy: end` so traversal inspects the full subtree/ancestry instead of stopping at the immediate neighbor.
- **Match Suppression Comments with `kind: comment` + `regex:`:** Comments are not matched by expression `pattern:` rules; match file-level suppressions explicitly via node kind and regex:
  ```yaml
  rule:
    kind: comment
    regex: 'eslint-disable(?!-next-line)|@ts-(ignore|expect-error)|biome-ignore'
  ```
- **Use Variadic Meta-Variables (`$$$`) & Optional `fix:`:** Match arbitrary argument lists with `$$$ARGS` (e.g., `console.log($$$ARGS)`). Add `fix:` when a deterministic rewrite is safe (review via `ast-grep scan -i` or apply via `ast-grep scan -U`; update snapshots with `ast-grep test -U`).

## Test Anti-Pattern Lint Mapping

1. **Anti-Pattern 1 (Private Internal Imports):** Block importing `*/internal/*` in tests via import-restriction lints; behavioral tautologies remain a code-review check.
2. **Anti-Pattern 2 (Excessive Mocking):** Warn or restrict module mocks (`vi.mock`, `jest.mock`, `unittest.mock.patch`, `allow_any_instance_of`) via `no-restricted-syntax` / linter rules where supported, allowing mocks on external I/O boundaries; spy-only assertions without state verification are flagged by warning or review.
3. **Anti-Pattern 3 (Hollow Assertions):** Block bare existence/exception assertions (`toBeDefined`, bare `toThrow`, Ruff `PT011`/`PT012`, `RSpec/UnspecifiedException`) via `vitest`/`jest` `no-restricted-matchers` or Ruff/RuboCop rules.
4. **Anti-Pattern 4 (Boundary & Failure Cases):** Not statically lintable; enforce via acceptance-criteria traceability (`SPEC.md` or issue/PR) and code review.
5. **Anti-Pattern 5 (Copy-Paste Bloat):** Enforce assertion caps (`vitest/max-expects`, `jest/max-expects`, `RSpec/MultipleExpectations`) and, where the linter supports AST callback scoping, test-block length caps (avoid flagging `describe` blocks).
6. **Ecosystem Gaps & `ast-grep` Fallback:** Biome, Oxlint, Clippy, and default Roslyn analyzers do not cover all test-anti-pattern AST checks out of the box. Propose `ast-grep` at the Step 1 Gate to enforce missing syntax checks (e.g., `expect($A).toBeDefined()`, bare `.toThrow()`, `vi.mock(...)` outside allowed paths) via `rules/*.yml` + `rule-tests/*.yml` instead of adding a second heavy linter (such as ESLint alongside Biome) or authoring custom plugins. Document unlinted items for code review only if `ast-grep` is declined.
7. **E2E Browser Guardrails:** When Playwright is configured, prefer `eslint-plugin-playwright` (`no-wait-for-timeout`, `prefer-web-first-assertions`, `no-raw-locators`, `no-nth-methods`, `no-skipped-test`) when ESLint is already installed. Otherwise (or in polyglot repos), instantiate the bundled `assets/templates/e2e-rules/*.yml` + `e2e-rule-tests/*.yml` (`ast-grep`) and optionally register `assets/templates/check-test-guardrails.mjs` as a pre-write hook or pre-commit fallback for two-layer defense-in-depth.
