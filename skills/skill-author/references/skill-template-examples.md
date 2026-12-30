# Skill Templates & Good / Bad Examples

## Table of Contents
1. [Minimal `SKILL.md` Skeleton](#1-minimal-skillmd-skeleton)
2. [Golden Example: Complete Minimal Production Skill](#2-golden-example-complete-minimal-production-skill)
3. [`description` Good vs. Bad Comparison](#3-description-good-vs-bad-comparison)
4. [Script Reference & Fallback Good vs. Bad Comparison](#4-script-reference--fallback-good-vs-bad-comparison)
5. [Mode A Evaluation Output Example (Compliance Summary & Evaluation Scenarios)](#5-mode-a-evaluation-output-example-compliance-summary--evaluation-scenarios)

---

## 1. Minimal `SKILL.md` Skeleton

````markdown
---
name: <lowercase-hyphen-name>
description: Use when <specific trigger scenarios and keywords within 50-150 chars>. Do not use for <related out-of-scope tasks>.
metadata:
  author: "<author-or-team>"
  tags:
    - <tag-1>
    - <tag-2>
---

# <Skill Title>

## Purpose

<1-2 sentences stating the skill's exact purpose and output language policy.>

## Prerequisites

- <Required inputs, context, or read access.>
- Optional: <Optional CLI tools or workspace files.>

## Instructions

### Guardrails
- <File boundary: chat-only unless explicitly instructed to write files.>
- <Safety boundary: no silent installs, no agent config directory access, redact secrets with `<REDACTED>`, confirm before destructive actions.>

### Auxiliary References (Include Only If Present)
- Read [references/<topic>.md](references/<topic>.md) only when <specific condition>.

### Workflow
#### Step 1: <Input Check & Fallback>
- <Collect required inputs; define fallback if inputs or tools are missing.>

#### Step 2: <Core Execution & Branching>
- <Imperative steps and decision tree.>

#### Step 3: <Self-Verification & Output>
- <Verify output against constraints before responding.>

### Output Format
<Explicit headings, table, or code block template.>

## Examples

**Input**: `<Representative user request>`

**Output**:
```markdown
<Expected structured output>
```

## Limitations

- <Scope boundaries, read-only defaults, or unsupported cases.>

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| <Common failure> | <Likely root cause> | <Concrete recovery action> |
````

---

## 2. Golden Example: Complete Minimal Production Skill

The example below demonstrates appropriate conciseness, metadata, guardrails, fallback handling, examples, limitations, and troubleshooting for a single-purpose skill.

````markdown
---
name: pr-release-notes
description: Use when drafting user-facing release notes or changelogs from a git diff or PR summary. Do not use for code review or edits.
metadata:
  author: "skills-maintainers"
  tags:
    - release-notes
    - changelog
    - pull-requests
---

# PR Release Notes Generator

## Purpose

Generate clear, user-facing release notes from code changes without exposing internal implementation trivia. Write output in the same language as the user's input.

## Prerequisites

- A `git diff`, commit log, or PR summary describing the changes.
- Optional: Read-only `git` CLI access in the target repository.

## Instructions

### Guardrails
- **Read-Only Default**: Output release notes in chat only. Do not edit `CHANGELOG.md` or repository files unless explicitly asked.
- **No Silent Environment Changes**: Never auto-install missing tools (such as `git`) or modify repository configuration.
- **No Agent Config Directory Access**: Never read or reference agent-internal configuration directories; pass settings via explicit parameters or environment variables.
- **No Fabrication**: Include only changes supported by the provided diff, commits, or PR description.
- **Sensitive Data Redaction**: Replace any exposed tokens, internal URLs, or credentials with `<REDACTED>`.
- **Bounded Retries**: Ask at most 3 clarifying questions when change context is missing; do not loop or guess.

### Workflow
#### Step 1: Collect Change Context
1. Inspect the provided `git diff`, commit log, or PR summary.
2. **Fallback**: If no diff or change description is provided and `git` is unavailable, ask the user for the commit range or a brief list of changes rather than guessing.

#### Step 2: Categorize & Translate to User Impact
1. Group each user-visible change under **Features**, **Fixes**, or **Breaking Changes** (omit empty sections).
2. Exclude internal refactors, test-only updates, and formatting tweaks unless they affect users or public APIs.
3. Rewrite each item in 1 concise bullet explaining user impact.

#### Step 3: Verify & Output
Confirm every bullet maps to an actual change, contains no internal jargon or secrets, and matches the format below.

### Output Format
Use the following Markdown sections (omit empty sections):

```markdown
### Breaking Changes
- **<Area>**: <What changed and migration action required>

### Features
- **<Area>**: <User-visible capability added>

### Fixes
- **<Area>**: <Bug resolved and observable effect>
```

## Examples

**Input**: `git diff v1.2.0..v1.3.0` showing a new `--json` CLI flag and a fixed null-pointer crash when config is empty.

**Output**:
```markdown
### Features
- **CLI**: Added `--json` output flag for machine-readable reports.

### Fixes
- **Config Loader**: Prevented crash when loading an empty configuration file.
```

## Limitations

- Guide-only skill operating in read-only chat mode; does not commit or push `CHANGELOG.md` changes.
- Cannot infer unstated user impact when only a PR title with no diff or summary is given.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Empty or vague diff | Missing commit range or squash summary | Ask the user for the target base branch, tag range, or bulleted summary |
| Internal secrets in diff | Hardcoded token or private URL in commit text | Replace sensitive values with `<REDACTED>` before outputting |
````

---

## 3. `description` Good vs. Bad Comparison

- **Bad**:
  > `A helpful assistant for developers that can review code, write docs, and manage releases.`
  - **Why it fails**: Violates Single Responsibility, uses vague filler words, lacks `Use when ...` trigger phrasing in the first 57 characters, omits non-trigger boundaries, and causes frequent false activation.
- **Good**:
  > `Use when reviewing pull requests or git diffs for security, layer, and complexity defects. Do not use for writing code fixes.`
  - **Why it works**: Places `Use when ...` at the very start (within 57 chars), stays concise (125 chars, inside the 50-150 char target), avoids vague words, and defines an explicit non-trigger boundary.

---

## 4. Script Reference & Fallback Good vs. Bad Comparison

- **Bad**:
  > `Read scripts/check.py completely to understand how it works, install any missing libraries with pip install, and run it on the repository.`
  - **Why it fails**: Wastes context tokens by reading full script source, silently mutates the user's environment, and lacks error fallback.
- **Good**:
  > `Run python scripts/check.py --help first to inspect CLI options without reading the full source. If required packages or Python are unavailable, do not install them automatically; report the missing dependency command to the user and fall back to manual static inspection.`
  - **Why it works**: Uses black-box execution to save tokens, respects environment boundaries, and defines a clean fallback path.

---

## 5. Mode A Evaluation Output Example (Compliance Summary & Evaluation Scenarios)

The snippet below shows the expected Step A4 closing output for the `pr-release-notes` Golden Example above:

```markdown
### Compliance Summary
- `Frontmatter`: `name: pr-release-notes` (16 chars, lowercase-hyphen), `description` 125 chars with `Use when ...` at char 0 and `Do not use for ...`, block YAML `metadata` (`author` quoted string, `tags` block list of 3 items)
- `Structure`: `SKILL.md` well under 500 lines; includes `Purpose`, `Prerequisites`, `Instructions`, `Examples`, `Limitations`, and `Troubleshooting`; no `references/` files > 100 lines
- `References`: None required for this minimal skill; 0 orphaned files (if added, use 1-level Markdown links)
- `Portability`: Forward slashes only, user input language policy respected, no host-specific paths
- `Guardrails`: Read-only default, no auto-install, no agent config dirs, `<REDACTED>` redaction, bounded retries (max 3 clarifying questions)

### Evaluation Scenarios
- **Common / Happy Path**: "Draft release notes from `git diff v1.2.0..v1.3.0` adding a `--json` flag and fixing an empty-config crash." -> Activates; outputs grouped **Features** and **Fixes** bullets without editing `CHANGELOG.md`.
- **Edge / Missing-Context Path**: "Write release notes for our next release." (no diff, commits, or PR summary; `git` unavailable) -> Activates; asks at most 3 clarifying questions instead of fabricating changes.
- **Negative / Non-Trigger Path**: "Review this pull request diff for security vulnerabilities and suggest code fixes." -> Does not activate (explicitly excluded by `Do not use for code review or edits.`).
```
