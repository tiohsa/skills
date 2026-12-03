# SPEC: Revise `agent-first-architecture` Skill (v2.5.0) from EGM Review Findings

## 1. Goal
- Resolve all 4 Blocker, 5 Major, and 2 Nit findings from `consolidated_review_report.md` across `skills/agent-first-architecture/` (`SKILL.md`, `README.md`, and `templates/*`), simplifying speculative scaffolding while tightening architectural boundaries, safety guards, and template-to-doc accuracy.

## 2. Non-goals / Out-of-scope
- Do not modify files outside `skills/agent-first-architecture/` (in particular, do not touch `.agents/skills/agent-first-architecture/` or other skills such as `spec-author` / `code-review-gate`).
- Do not rename `templates/` to `assets/` or delete existing template filenames under `templates/` (preserve `gh skill` and reference compatibility).
- Do not introduce custom AST linter plugins, bespoke `SPEC.md`/`feature-map.json` traceability parsers, or full RFC sections (`Alternatives Considered`, `Proposed Architecture`) into `SKILL.md`.
- Do not add automated legacy code migration, CI/CD provider provisioning, or IaC hardening workflows.

## 3. Acceptance Criteria
- [ ] **Happy Path — Dependency Boundaries & Cross-Language Mapping (`B-1`):** `SKILL.md` L57 uses `infrastructure -> adapters -> application -> domain` (defining `->` as "may import from"), Step 3.1 explicitly forbids `adapters -> infrastructure` (Standard), `features -> entry-points` (Lite), `core -> <existing-root>/features` (Brownfield), and inward/feature imports from `contracts/`, and replaces the mandatory `index.*` barrel rule with blocking external imports into `*/internal/*` (with per-ecosystem mappings for JS/TS, Python, Ruby/Packwerk, Rust, and .NET, plus Rails `app/` / Next.js `src/app/` Brownfield root guidance).
- [ ] **Happy Path — Scaffolding Simplification & Artifact Consistency (`B-2`, `M-5`):** Generated repository trees in `SKILL.md` remove orphaned/speculative files (`agents/rules/_sections.md`, `agents/rules/_template.md`, `_reference-example/`, and lint-duplicated `architecture-*.md` / `quality-guardrails.md`), make `contracts/` conditional on multi-runtime boundaries, and point `AGENTS.md.tmpl` to the first implemented feature plus a compact rule index linking active `agents/rules/*.md` files. Step 4 instructs creating/locating the logging wrapper and `.gitignore` entries for `logging-and-secrets-rules.md`, and notes Lite/Brownfield layer-name substitutions for `database-rules.md` and `testing-rules.md`.
- [ ] **Happy Path — Conditional Layer 3 Verification & Template Parity (`B-3`):** `SKILL.md` defaults Layer 3 to the repository's native task runner (`package.json`, `Makefile`, `pyproject.toml`, `Cargo.toml`) and scopes `verification/feature-map.json` + `verification/verify-cli.*` as conditional on E2E/browser verification. When used, `SKILL.md` matches `templates/feature-map.json` (removing the nonexistent `memory` field, clarifying optional vs. required `runtime` / `selectors` fields for CLI/API repos, fixing `$schema` in `feature-map.json`) and documents `verify-cli.mjs` env vars (`VERIFY_*_CMD`, `VERIFY_FAIL_FAST=1`), CWD requirement, and JSON schema, while `templates/verify-cli.mjs` adds a configurable `timeout` and preserves both head and tail output on failure.
- [ ] **Happy Path — Calibrated Claims, Non-Goals, Limits & Tool Configs (`B-4`, `M-1`, `M-4`):** `SKILL.md` includes concise `## Non-Goals` and `## Limits & Trade-offs` bullets (3–5 lines each), calibrates all capability claims to standard installed linters (explicitly distinguishing static-blocked checks vs. warnings vs. review rules, and documenting Biome/Oxlint/Rust/.NET gaps), bans file-level suppressions everywhere while allowing rule-scoped inline suppressions with comments only on external-SDK/generated boundaries, completes suppression directives (`@ts-expect-error`, `# type: ignore`, `# noqa`, `#pragma warning disable`), makes `SPEC.md` optional alongside issue/PR acceptance criteria (linking `spec-author` / `code-review-gate` as optional companions), and adds a Step 5 negative/canary verification check confirming guardrails reject intentional violations.
- [ ] **Error / Boundary Case — Test DB Safety & Solo Anti-Tampering (`M-2`, `M-3`):** `SKILL.md` recommends framework-native DB/transaction isolation before `templates/test-support.ts.tmpl`, aligns the Step 1 Gate prompt to `concurrent integration/DB tests`, and `templates/test-support.ts.tmpl` `assertSafeTestDatabase()` checks `NODE_ENV` and `RAILS_ENV` in addition to `VERCEL_ENV`/`APP_ENV`/`DEPLOY_ENV` and fails closed if `DATABASE_URL` points to a non-local host without an explicit test override (`[ASSUMPTION]` default allowlist: `localhost`, `127.0.0.1`, `::1`, or `_test` DB name suffix). Step 5.3 replaces bypassable `ALLOW_GUARDRAIL_EDIT=1` hooks with agent-harness write-`deny` rules on guardrail paths for solo repos (retaining `CODEOWNERS` + CI `git diff --name-only origin/main...HEAD` for PR repos, and specifying `git config core.hooksPath .githooks` if hooks are used).
- [ ] **Style / Structure — Section Ordering, Terminology & Polish (`N-1`, `N-2`):** `SKILL.md` orders `## When to Use` and `## Core Principles` before `## Language & Execution Boundaries` and `## Bundled Templates`, adds a blank line after YAML frontmatter, uses Markdown links for `./templates/*` and backticks for `<placeholder>`, standardizes `Step 1` / `Step 1 Gate` (removing `Phase 1`), removes unexplained jargon (`Level 3 Progressive Disclosure`, `Cal.com-style`, `nuance-heavy`, `big-bang`, `safest, cleanest`), unifies `verify-cli` naming, adds DB lock-safety guidance (`NOT VALID` / `lock_timeout` / concurrent index creation) to `templates/database-rules.md`, and syncs `README.md` with all changes.
- [ ] **Backward Compatibility:** `SKILL.md` frontmatter `name` remains `agent-first-architecture`, `version` bumps to `2.5.0`, all 8 existing filenames in `templates/` remain present and referenced via 1-level `./templates/...` forward-slash paths, and `node --check templates/verify-cli.mjs && node templates/verify-cli.mjs --help` exits `0`.

## 4. Public API / DB Schema
- **Skill Metadata (`SKILL.md` YAML frontmatter):** `name: agent-first-architecture`, `metadata.version: 2.5.0`.
- **CLI Contract (`templates/verify-cli.mjs`):** Preserves `--help` / `-h`, `VERIFY_TYPECHECK_CMD`, `VERIFY_LINT_CMD`, `VERIFY_TEST_CMD`, `VERIFY_E2E_CMD`, `VERIFY_FAIL_FAST=1`, and adds optional `VERIFY_STEP_TIMEOUT_MS` (`[ASSUMPTION]` default `300000` ms). Preserves JSON report top-level fields (`status`, `totalDurationMs`, `timestamp`, `checks[]`).
- **Helper Contract (`templates/test-support.ts.tmpl`):** Preserves exported `createTestRun`, `CleanupRegistry`, and `assertSafeTestDatabase` signatures.
- **DB Schema:** None.

## 5. Constraints
- **Security:**
  - Package installation boundary remains strictly approval-gated before executing any install command.
  - `assertSafeTestDatabase()` must fail closed on protected environments (`NODE_ENV`, `RAILS_ENV`, `VERCEL_ENV`, `APP_ENV`, `DEPLOY_ENV`) and non-local `DATABASE_URL` hosts unless explicitly overridden.
  - Solo anti-tampering must not claim that shell-settable env vars (`ALLOW_GUARDRAIL_EDIT=1`) enforce human-only authorization.
- **Performance / Context Budget:**
  - `SKILL.md` must remain `<= 300` lines (well under the 500-line skill guideline).
  - `templates/AGENTS.md.tmpl` must remain `< 100` lines.

## 6. Required Tests
- **Unit:**
  - `templates/verify-cli.mjs`: verify `--help` exits `0`; verify missing `feature-map.json` and zero `VERIFY_*_CMD` emit `status: "failed"` and exit `1`; verify a timed-out command fails cleanly with timeout error recorded; verify long stdout/stderr retains both head and tail.
  - `templates/test-support.ts.tmpl`: verify `assertSafeTestDatabase()` throws for `NODE_ENV=production`, `RAILS_ENV=staging`, and remote `DATABASE_URL` hosts, and passes for local `localhost` / `_test` URLs.
- **Integration / E2E:**
  - Syntax and JSON validity checks: `node --check templates/verify-cli.mjs`, `node -e 'JSON.parse(require("fs").readFileSync("templates/feature-map.json","utf8"))'`.
  - Static link/consistency checks on `SKILL.md`: line count `<= 300`, zero occurrences of `Phase 1`, `_sections.md`, `domain -> application`, or `Cal.com-style`, and all `./templates/*` paths resolve to existing files.
- **Regression:**
  - Confirm `templates/AGENTS.md.tmpl` stays `< 100` lines and `git status` shows changes strictly inside `skills/agent-first-architecture/`.
