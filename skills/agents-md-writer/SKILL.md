---
name: agents-md-writer
description: Use when creating, auditing, or consolidating repository AGENTS.md rules. Do not use for Spec Kit constitution.md, README edits, or one-off Q&A.
metadata:
  author: "skills-maintainers"
  tags:
    - agents-md
    - documentation
    - repository-setup
    - coding-agents
---

# AGENTS.md Writer

## Purpose

Create practical, grounded, and agent-agnostic repository instructions (`AGENTS.md`) for AI coding agents. Leave future agents with enough context to work safely and idiomatically across any tool without turning the file into a vendor-locked config or a generic policy dump.

## Prerequisites

- Read access to the target repository root (e.g., `README.md`, build/test/lint configs, CI workflows, and directory layout).
- Explicit user approval and write permission only when instructed to save `AGENTS.md` or update/delete legacy instruction files; read-only chat drafts and audits require only read access.

## When to Use

Use this skill when the user wants project-specific instructions for coding AIs, including:

- Creating a new `AGENTS.md` (the open standard for AI coding agents).
- Updating, reviewing, or auditing an existing `AGENTS.md`.
- Migrating or aligning user-named repo-tracked instruction files (such as `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, or `.github/copilot-instructions.md`) into a unified, tool-neutral `AGENTS.md`.
- Turning scattered README, docs, CI workflows, scripts, or user preferences into durable coding-agent guidance.
- Adding workspace conventions for setup, build, test, lint, formatting, architecture boundaries, code review, security, or escalation rules.

For one-off implementation guidance that should not be saved in the repo, answer normally instead of creating an agent instruction file.

## Core Principles

- **Agent-agnostic by default**: Write `AGENTS.md` as a portable, tool-neutral specification that works across any coding agent. Avoid embedding vendor-specific CLI commands, proprietary frontmatter, tool-specific slash commands, or vendor-specific agent configuration directories inside `AGENTS.md`.
- **Specific and observable**: Write rules that help during real code changes. Replace generic reminders ("write clean code", "be careful") with exact project commands, file paths, package names, and concrete examples.
- **Grounded in repository evidence**: Derive every command and path from actual repo files (`package.json`, `Makefile`, `pyproject.toml`, `.github/workflows/`, etc.). Never invent commands or guess conventions; record unknowns explicitly if needed.
- **Concise and within context budgets**: Keep files compact (around 40-120 lines and well under 32 KiB) so any coding agent can read the entire instruction chain without truncation or context bloat.
- **Living documentation, not a task dump**: Keep persistent repository norms in `AGENTS.md`, and keep transient implementation plans in issues, PRs, or chat.

## Instructions

### Guardrails

- **File Write Boundary**: Default to read-only chat output for drafts, audits, and consolidation proposals. Do not create, overwrite, modify, or delete `AGENTS.md` or legacy instruction files without explicit user approval. Before overwriting an existing `AGENTS.md` or deleting/modifying legacy files, check `git status` (warn if uncommitted changes exist; in non-git environments, ask the user to confirm a manual backup) and request explicit confirmation.
- **Secrets, PII & Path Hygiene**: Never include API keys, tokens, credentials, PII, or private/host-specific local paths in `AGENTS.md` or chat output. Redact any encountered sensitive values with `<REDACTED>`. Normalize in-repository paths to repository-relative paths using forward slashes (`/`). Output redaction is best-effort only and does not replace dedicated secret scanners.
- **No Auto-Installation**: Never auto-install missing tools, runtimes, linters, or packages while inspecting or validating a repository.
- **Exploration Exclusions & Budget**: Skip `.env`, `.env.*` (except committed example/template files containing no real values), credential files, `.git/`, `node_modules/`, `vendor/`, `dist/`, `build/`, lockfiles, and binaries. Never traverse home-level directories, agent-internal state directories, or vendor-specific agent configuration directories. Cap exploration to project manifests, CI configs, top-level layout (plus relevant monorepo package roots), and relevant repo-tracked instruction files.
- **Bounded Retries & Stop Cap**: Stop and ask the user if multiple plausible repository roots remain ambiguous, manifests or instruction files are unreadable, or conflicting rules lack clear precedence. Do not loop on failed reads or run unbounded repository scans (stop after 1 failed attempt and report the gap).
- **Output Language Boundary**: Write both the chat summary and the drafted `AGENTS.md` in the user's language by default (unless the user explicitly overrides the language), while keeping commands, paths, package names, APIs, and identifiers in their original spelling.

### Workflow

1. **Identify the repository root and route the mode**
   - Prefer the current working directory when it contains `.git`, or use the path specified by the user.
   - If multiple project roots exist, inspect enough context to pick the active one and state the assumption briefly (or ask if ambiguous).
   - Route into one mode:
     - **Mode A (Create)**: No `AGENTS.md` exists, or it is empty/template-only.
     - **Mode B (Audit & Update)**: An existing `AGENTS.md` needs review, refresh, or refinement.
     - **Mode C (Consolidate)**: Multiple repo-tracked instruction files exist (e.g., user-named repo-tracked instruction files such as `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, or `.github/copilot-instructions.md`) and should be unified into `AGENTS.md`.
   - **Empty / doc-less repository fallback**: If the repository is empty or has no `README.md`, manifests, or CI configs, do not invent commands or conventions. Draft a minimal scaffold with a populated `Unknowns / Ask Before Assuming` section and ask the user to confirm missing details.

2. **Check for existing instruction files across the hierarchy**
   - Inspect the root and relevant subdirectories (such as `packages/*` or `services/*`) for `AGENTS.md`, `AGENTS.override.md`, and user-named repo-tracked instruction files (such as `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, or `.github/copilot-instructions.md`). Do not traverse home-level directories, agent-internal state directories, or vendor-specific agent configuration directories.
   - Preserve useful project-specific guidance when updating existing files instead of replacing them wholesale.
   - When consolidating tool-specific files into `AGENTS.md`, strip out vendor-specific directives and keep universal repository rules.

3. **Investigate the repository before writing**
   - Respecting the exploration exclusions and budget, read the main `README.md`, package/build configs, test/lint/formatter configs, CI workflows, contribution guides, and helper scripts.
   - Inspect the top-level directory layout to understand module and ownership boundaries.

4. **Decide target file(s) and scope**
   - Default to `{repo_root}/AGENTS.md` as the single, agent-agnostic source of truth.
   - For large monorepos, place shared norms in `{repo_root}/AGENTS.md` and package-specific rules in nested `{package}/AGENTS.md` (since agents traverse from root down and prioritize the file nearest the edited path).
   - If the user wants compatibility with tools that look for other filenames, suggest lightweight bridges (such as symlinks or thin pointer files) separately rather than duplicating rules or polluting `AGENTS.md` with tool-specific syntax.

5. **Draft from the reference template**
   - Read [references/agents-template.md](references/agents-template.md) when drafting the instruction file as a structural starting point, omitting sections that do not apply to the repository.
   - Match both the draft `AGENTS.md` and the chat summary to the user's language by default (unless explicitly overridden), keeping commands, paths, package names, APIs, and identifiers in their original spelling.

6. **Write or propose the instruction file**
   - Prioritize sections in this order (matching [references/agents-template.md](references/agents-template.md)):
     1. Project Overview
     2. Setup & Commands
     3. Coding Conventions
     4. Testing & Validation
     5. Working Principles (optional: include concise behavioral guardrails such as stating assumptions, simplicity, surgical diffs, and bounded verification when helpful)
     6. Protected Files & Safety Boundaries
     7. PR & Review Guidelines (written in tool-neutral terms)
     8. Unknowns / Ask Before Assuming (conditional: include only when critical commands or conventions could not be verified from the repo)
   - Call out auto-generated code (e.g., `src/generated/`), lockfiles, migrations, snapshots, and vendored code that should not be edited manually.
   - Define clear escalation points: when an agent must ask before destructive actions, schema migrations, dependency upgrades, credential handling, or external network operations.
   - Output the draft in chat by default; write to disk only after explicit user approval (and `git status` check + overwrite confirmation for existing files).

7. **Validate and verify (Gate)**
   Verify commands, paths, and package names against repository config files without running side-effectful commands unless explicitly asked. Confirm every item below passes before finalizing:
   - [ ] Total length is `<= 120` lines and `< 32 KiB` (well within agent context budgets).
   - [ ] `0` unresolved template placeholders (`TODO`, `TBD`, or unfilled `<...>` markers).
   - [ ] Every command, path, and package name exists in repository configs or is listed under `Unknowns / Ask Before Assuming` / marked unverified.
   - [ ] Zero vendor-specific jargon, proprietary CLI flags, slash commands, or vendor-specific agent configuration directory paths.
   - [ ] Zero API keys, tokens, credentials, PII, or private/host-specific local paths (`<REDACTED>` applied where needed).
   - [ ] No files overwritten, modified, or deleted without `git status` check and explicit user approval.
   - [ ] Note how the user can verify loading (e.g., asking their coding agent in the target directory to summarize active repository instructions) and state clearly if any checks were skipped.

8. **Summarize for the user**
   Return a concise chat summary in the user's language (unless overridden) using this structure:

   ```markdown
   ### Summary
   - **Mode**: Mode A (Create) / Mode B (Audit & Update) / Mode C (Consolidate)
   - **Files**: `<proposed-only, created, or updated relative paths>`
   - **Key Rules Captured**: `<bullet list of repo-grounded rules>`
   - **Conflicts / Unverified / Unknowns**: `<resolved conflicts, unverified commands, open questions>`
   - **Verification Note**: `<how to verify loading; note any unexecuted checks>`
   ```

## Quality Bar & Updating Rules

- Read the entire existing file before editing or proposing updates to it.
- Preserve working headings and local conventions; remove obsolete items only when contradicted by repository evidence.
- When instructions conflict across levels, keep the more specific/local rule and mention the conflict in the summary.
- Never include API keys, tokens, credentials, PII, or private/host-specific local paths; redact any encountered sensitive values with `<REDACTED>`.

## Examples

### Example 1: Mode A (Create a new `AGENTS.md`)

Prompt:

```text
Read this repository's package.json and CI workflows, and draft an AGENTS.md for AI coding agents.
```

Resulting `AGENTS.md` draft (returned in chat by default):

```markdown
# AGENTS.md

## Project Overview
- **Purpose**: TypeScript monorepo managed with pnpm.

## Setup & Commands
- Install dependencies: `pnpm install`
- Run all tests: `pnpm test`
- Lint & format: `pnpm lint`

## Protected Files & Safety Boundaries
- **Do not edit manually**: `src/generated/`, lockfiles
- **Ask before acting**: Database migrations or adding production dependencies
```

### Example 2: Mode C (Consolidate existing instruction files)

Prompt:

```text
Audit AGENTS.md and consolidate universal rules from CLAUDE.md and .cursorrules without deleting legacy files yet.
```

Resulting chat response summary (read-only proposal):

```markdown
### Summary
- **Mode**: Mode C (Consolidate)
- **Files**: Proposed draft for `AGENTS.md` (no files written; legacy files left untouched)
- **Key Rules Captured**: Unified `pnpm test` / `pnpm lint`, `src/generated/` protection, and migration approval gate; stripped vendor-specific directives
- **Conflicts / Unverified / Unknowns**: Kept narrower package rule for `packages/api` over root rule; `pnpm e2e` marked unverified (not found in CI)
- **Verification Note**: Confirm `git status` and approve before writing `AGENTS.md` or removing legacy files
```

## Limitations

- Cannot verify commands or scripts that require unavailable local runtimes, private registries, or CI-only credentials; commands are verified statically in configs and unverified commands must be marked as such.
- Produces tool-neutral `AGENTS.md` files by default; proprietary frontmatter, slash commands, and vendor-specific agent configuration directories are omitted.
- Does not replace human-facing onboarding documentation in `README.md`.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| --- | --- | --- |
| Existing repo-tracked instruction files (e.g., `CLAUDE.md`, `.cursorrules`) and `AGENTS.md` conflict | Multiple tool-specific instruction files accumulated over time | Use Mode C to consolidate universal rules into `AGENTS.md`, keep the more specific/local rule on conflicts, and request approval before altering legacy files |
| Generated `AGENTS.md` exceeds 120 lines or 32 KiB | Entire `README.md` or verbose prose was copied into the file | Trim to actionable commands, boundaries, and file paths; move deep reference material to `docs/` |
| Build or test commands in the draft are speculative | Repository manifests (`package.json`, `Makefile`, `pyproject.toml`) were not checked | Inspect actual repo configs and CI workflows first, list gaps under `Unknowns / Ask Before Assuming`, and label unverified commands |
| Repository is empty or has no manifests/docs | New or bare repository with no verifiable conventions | Apply the empty/doc-less fallback: draft a minimal scaffold, record unknowns, and ask the user to confirm commands and boundaries |
