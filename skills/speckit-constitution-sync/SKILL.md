---
name: speckit-constitution-sync
description: Use when generating or auditing Spec Kit's constitution.md as a pointer to AGENTS.md. Do not use for authoring AGENTS.md or feature specs.
metadata:
  author: "skills-maintainers"
  tags:
    - spec-kit
    - constitution
    - agents-md
    - single-source-of-truth
---

# Spec Kit Constitution Sync

## Purpose

Prevent dual maintenance between Spec Kit's `.specify/memory/constitution.md` and the repository's rules Single Source of Truth `<sot-file>` (default: `AGENTS.md`, plus directly linked rule files) by centralizing detailed engineering rules in `<sot-file>` and generating or auditing `constitution.md` as a slim pointer with minimal operational principles. Write responses in the same language as the user's input.

## Prerequisites

- Read access to `<sot-file>` (default: `AGENTS.md`, or a user-specified rule file) and the specification SoT directory (e.g., `docs/`), or user-provided excerpts.
- Optional: An existing `.specify/memory/constitution.md` (when running in audit/slimming mode).

## Instructions

### Guardrails

- **Read-Only Default**: Output Markdown and diff proposals in chat only; do not create or overwrite workspace files unless the user explicitly instructs you to write to disk.
- **No Editing of `<sot-file>`**: Never modify `<sot-file>` itself. Report missing rules, conflicts, or improvements only as bulleted copy-pasteable migration/improvement proposals.
- **Existing File Protection**: Even when explicitly asked to update `.specify/memory/constitution.md`, check `git status`, warn the user if the file or working tree has uncommitted changes, and request overwrite confirmation if the file already exists. In non-git environments or pasted-text runs, skip `git status` and fall back to requesting a manual backup before overwrite confirmation.
- **No Environment Changes or Internal State Access**: Never auto-install missing tools such as `specify-cli`. Never read or reference agent-internal state directories storing credentials, caches, history, or personal settings. Restrict exploration strictly to `<sot-file>` and 1st-level rule documents explicitly linked from it via relative paths inside the repository.
- **Secrets & Path Hygiene**: Normalize all in-repository paths to repository-relative paths using forward slashes (`/`). Redact out-of-repo local absolute paths (host- or user-specific paths), API keys, tokens, and PII with `<REDACTED>`. Output redaction is best-effort suppression only (secrets may already be exposed upon LLM input), so assume pre-commit/CI secret scanners (e.g., `gitleaks`) are used alongside this skill.
- **Bounded Exploration, Stop Cap & Exceptions**: Limit traversal to `<sot-file>` and directly linked 1st-level files; never scan the entire repository unboundedly, and stop rather than retrying failed reads or expanding scope after a Step 1 abort. Reject `..` path traversals or symlinks resolving outside the repository root; record 2nd-level links without following them. Do not traverse the contents of external URLs (`http://`, `https://`), binary files, directory links, or overly large files (`> 100 KiB` or `> 1,000 lines`)—record only the path and note them as untracked.

### Workflow

#### Step 1: Input Check and Mode Routing

1. Inspect the target repository for the presence and contents of (or request pasted excerpts if file access is unavailable):
   - `<sot-file>` (default: `AGENTS.md`, or a user-specified path such as `docs/rules.md`) and directly linked 1st-level rule file paths.
   - Specification SoT directory (e.g., `docs/`). If absent, mark as `Unset` (and omit the corresponding line). If multiple candidates coexist ambiguously (e.g., `docs/` and `specs/`), ask the user instead of guessing.
   - Existing `.specify/memory/constitution.md`.
2. **Fallback (Missing, Empty, or Template-Only `<sot-file>`)**:
   - If `<sot-file>` is missing, empty, or contains only an unfilled boilerplate template, do not invent technical rules. Abort immediately, do NOT output empty Output Format sections 1–5, and return only the guidance message asking the user to create/populate `<sot-file>` first or specify the SoT rule file path.
3. **Mode Routing**:
   - **Mode A (New Generation)**: `.specify/memory/constitution.md` does not exist, or remains an unedited initial template (e.g., unreplaced placeholders such as `[PROJECT_NAME]` or `[PRINCIPLE_1_NAME]` remain with no project-specific rules).
   - **Mode B (Audit & Slimming)**: `.specify/memory/constitution.md` already contains project-specific rules.

#### Step 2: Extraction and Duplication/Consistency Audit

1. Extract **reference metadata only** from `<sot-file>` (and its 1st-level links)—never copy rule bodies:
   - Required rule, architecture-boundary, and testing file paths (e.g., `AGENTS.md`, `docs/rules/testing.md`), annotated with existence status (`verified`, `unverified`, or `untracked`).
   - Mandatory verification command names only (keep execution details and long instructions in `<sot-file>`).
   - Boundary between the spec SoT directory (`<docs-dir>/`, omit if unset) and the `.specify/` working area.
   - Whether `<sot-file>` already defines an output language rule.
2. **Additional Checks for Mode B**:
   - Audit existing `constitution.md` items and classify each under one of five per-item statuses:
     - **Duplicate**: Detailed rules already covered in `<sot-file>` (coding style, directory trees, detailed E2E steps) → delete and replace with a pointer reference.
     - **Unique Principle**: Important rules present only in `constitution.md` → do not delete silently; recommend migrating to `<sot-file>` with a copy-pasteable snippet.
     - **Conflict (Needs Review)**: Rules contradicting `<sot-file>` → treat `<sot-file>` as the SoT candidate without silently picking a side; flag for human review before integration.
     - **Broken Link**: Referenced file path does not exist → propose fixing or removing the path.
     - **Already Slim (No Action)**: Item already follows pointer format with no duplicates, conflicts, or broken links → no change needed for this item.
   - **Whole-File Verdict**: If every audited item is `Already Slim (No Action)`, mark the overall Mode B result as **No Changes Needed (Already Slim)** and omit the draft output.
   - **Preserve Spec Kit Metadata**: If existing `constitution.md` includes Spec Kit metadata lines (`Version`, `Ratified`, `Last Amended`) or a `Governance` section, preserve them to avoid breaking downstream commands unless the user explicitly asks to remove them.

#### Step 3: Pointer-Style `constitution.md` Generation

Draft `.specify/memory/constitution.md` following these rules (omit if Mode B whole-file result is `No Changes Needed (Already Slim)`):

- **Conciseness**: Keep within **60 lines max (target: 30–50 lines)**, including any preserved Spec Kit metadata.
- **Pointer & Mandatory Read Instruction**: Do not duplicate rule bodies; explicitly state that `<sot-file>` is the Single Source of Truth and that agents must read and follow `<sot-file>` plus any directly linked 1st-level rule file paths before planning or implementation (do not list `<sot-file>` twice).
- **Verification Command Slot**: List the mandatory verification command names extracted in Step 2, deferring details to `<sot-file>`.
- **Spec SoT Safety Boundary**: Treat `.specify/` as a working area and require human review/approval before merging into `<docs-dir>/` (omit the `<docs-dir>/` line if unset).
- **Avoid Language Rule Duplication**: Include `<output-language>` only if `<sot-file>` does not already specify an output language rule.
- **Path Normalization**: Use forward-slash (`/`), repository-relative paths for all repository files.

#### Step 4: Self-Verification and Output

Verify every item below before outputting and fix any violation:

- [ ] No detailed rules from `<sot-file>` are duplicated in the draft body.
- [ ] All referenced paths exist (or are explicitly marked as unverified/untracked).
- [ ] Draft stays within 60 lines max (target: 30–50 lines).
- [ ] All in-repo paths use `/` relative notation, with no secrets or out-of-repo local absolute paths.
- [ ] In Mode B, conflicts are checked and flagged as `Conflict (Needs Review)`.
- [ ] In Mode B, when unique principles or conflicts exist, the required order (`1. Migrate/resolve in <sot-file> first -> 2. Overwrite constitution.md after confirmation`) and data-loss warning are stated.
- [ ] Output strictly follows the Output Format (or returns guidance text only on Step 1 abort).

### Output Format

*Note: On a Step 1 abort, do not use this format; return only the abort reason and guidance message.*

#### 1. Mode & Reference Map

- **Mode**: Mode A (New Generation) / Mode B (Audit & Slimming)
- **Single Source of Truth**: `<sot-file>` (plus detected 1st-level auxiliary rule paths)
- **Spec SoT Directory**: `<docs-dir>/` (or `Unset`)

#### 2. Duplication & Consistency Audit Report (Mode B Only)

| Section / Item | Status | Action |
| :--- | :--- | :--- |
| `<item in constitution.md>` | Duplicate / Unique Principle / Conflict (Needs Review) / Broken Link / Already Slim (No Action) | Replace with pointer / Recommend migration to SoT / Confirm diff then integrate / Fix or remove path / No action needed |

*If every item is `Already Slim (No Action)`, record the whole-file result as `No Changes Needed (Already Slim)` and omit sections 3–4.*

#### 3. Migration & Conflict Proposals for `<sot-file>` (Mode B, When Applicable)

- **Recommended Migrations (Copy-Paste Ready)**: Bulleted additions for `<sot-file>` covering all `Unique Principle` items.
- **Conflicts Requiring Confirmation**: Side-by-side summary of `<sot-file>` vs. existing `constitution.md` for each `Conflict (Needs Review)` item, asking the user which rule should prevail.

#### 4. `.specify/memory/constitution.md` Draft

*(Omit if Mode B whole-file result is `No Changes Needed (Already Slim)`.)*

```markdown
# Project Constitution

## 1. Single Source of Truth
- `<sot-file>` is the Single Source of Truth for technical standards, architecture boundaries, code style, security, and verification procedures.
- Before planning or implementing, always read and follow `<sot-file>` and these directly linked rule files:
  - `<link-1>` (verified)
- Do not duplicate detailed rules in this file. Always update `<sot-file>` when rules change.

## 2. Verification Commands (See SoT for Details)
- `<cmd-1>` / `<cmd-2>` (see `<sot-file>` for execution conditions and options)
- Never mark verification as complete if environment constraints prevented execution; state the reason explicitly.

## 3. Spec SoT and Working Area Separation
- Treat `.specify/` as a **working area** for specification, design, and task breakdown.
- The team-agreed specification SoT is `<docs-dir>/`.
- Limit updates toward the SoT to diff drafts and merge only after **human review and approval**.

## 4. Output & Decision Principles
- Write specs, designs, and review reports in `<output-language>`.
- Document ambiguities and non-goals before implementation; humans make final decisions.
```

*Note: Only if `<sot-file>` does not already define an output language rule, include the `<output-language>` bullet in Section 4 with the resolved language; otherwise omit it. Omit the `<docs-dir>/` line when Spec SoT Directory is `Unset`, and if no 1st-level linked rule files exist, shorten the second bullet in Section 1 to `Before planning or implementing, always read and follow <sot-file>.` If the existing file contains Spec Kit metadata (`Version`, `Ratified`, `Last Amended`) or a `Governance` section, preserve them (e.g., at the bottom) while keeping the file within 60 lines.*

#### 5. Next Actions

- **Mode B with Unique Principles or Conflicts (Strict Order)**:
  1. **Apply migrations and resolve conflicts in `<sot-file>` first** (overwriting `constitution.md` beforehand would temporarily lose unique principles).
  2. After confirming `<sot-file>` is updated, review the diff and overwrite `.specify/memory/constitution.md` directly.
- **Mode A or Mode B without Migrations/Conflicts**:
  - Review the diff and save directly to `.specify/memory/constitution.md` (primary procedure).
- **Optional Spec Kit Command Workflow**:
  - If passing the draft to `/speckit-constitution` (or `/speckit.constitution`), explicitly instruct it to preserve the pointer structure and 60-line cap and update metadata only so template expansion does not re-bloat the file.

## Examples

### Example 1: Mode A (New Generation)

**Input**:
"We added Spec Kit to an existing repository that uses `AGENTS.md` and `docs/`. Generate a `constitution.md` draft without duplicating rules."

**Output**:

````markdown
### 1. Mode & Reference Map
- **Mode**: Mode A (New Generation)
- **Single Source of Truth**: `AGENTS.md`, `docs/rules/testing.md`
- **Spec SoT Directory**: `docs/`

### 4. `.specify/memory/constitution.md` Draft
```markdown
# Project Constitution

## 1. Single Source of Truth
- `AGENTS.md` is the Single Source of Truth for technical standards, architecture boundaries, code style, security, and verification procedures.
- Before planning or implementing, always read and follow `AGENTS.md` and these directly linked rule files:
  - `docs/rules/testing.md` (verified)
- Do not duplicate detailed rules in this file. Always update `AGENTS.md` when rules change.

## 2. Verification Commands (See SoT for Details)
- `pytest` / `ruff check` (see `AGENTS.md` for execution conditions and options)
- Never mark verification as complete if environment constraints prevented execution; state the reason explicitly.

## 3. Spec SoT and Working Area Separation
- Treat `.specify/` as a **working area** for specification, design, and task breakdown.
- The team-agreed specification SoT is `docs/`.
- Limit updates toward the SoT to diff drafts and merge only after **human review and approval**.

## 4. Output & Decision Principles
- Document ambiguities and non-goals before implementation; humans make final decisions.
```
(19 lines, within 60-line max; language rule omitted because `AGENTS.md` already defines it; omit N/A sections 2 and 3 in Mode A.)

### 5. Next Actions
- Review the diff and save directly to `.specify/memory/constitution.md`.
````

### Example 2: Mode B (Duplicate + Unique Principle + Conflict)

**Input**:
"Our `.specify/memory/constitution.md` duplicates Python lint rules, has an undocumented 'maintain public API backward compatibility' rule, and says 'tests are optional' while `AGENTS.md` requires `pytest`. Slim it down."

**Output**:

````markdown
### 1. Mode & Reference Map
- **Mode**: Mode B (Audit & Slimming)
- **Single Source of Truth**: `AGENTS.md`
- **Spec SoT Directory**: Unset

### 2. Duplication & Consistency Audit Report
| Section / Item | Status | Action |
| :--- | :--- | :--- |
| Detailed Python lint rules | Duplicate | Delete and replace with `AGENTS.md` pointer |
| Public API backward-compatibility rule | Unique Principle | Recommend migration to `AGENTS.md` |
| "Tests are optional" clause | Conflict (Needs Review) | Conflicts with `AGENTS.md` (`pytest` required); confirm before integration |

### 3. Migration & Conflict Proposals for `AGENTS.md`
- **Recommended Migrations (Copy-Paste Ready)**:
  - `- Maintain backward compatibility for public APIs; document migration steps for breaking changes.`
- **Conflicts Requiring Confirmation**:
  - `AGENTS.md` requires `pytest`, whereas `constitution.md` states tests are optional. Confirm standardizing on `AGENTS.md` (`pytest` required).

### 4. `.specify/memory/constitution.md` Draft
```markdown
# Project Constitution

## 1. Single Source of Truth
- `AGENTS.md` is the Single Source of Truth for technical standards, architecture boundaries, code style, security, and verification procedures.
- Before planning or implementing, always read and follow `AGENTS.md`.
- Do not duplicate detailed rules in this file. Always update `AGENTS.md` when rules change.

## 2. Verification Commands (See SoT for Details)
- `pytest` (see `AGENTS.md` for execution conditions and options)
- Never mark verification as complete if environment constraints prevented execution; state the reason explicitly.

## 3. Spec SoT and Working Area Separation
- Treat `.specify/` as a **working area** for specification, design, and task breakdown.
- Limit updates toward the SoT to diff drafts and merge only after **human review and approval**.

## 4. Output & Decision Principles
- Write specs, designs, and review reports in English.
- Document ambiguities and non-goals before implementation; humans make final decisions.
```
(18 lines, within 60-line max; language rule resolved to English because `AGENTS.md` does not define one, and `<docs-dir>/` omitted because Spec SoT Directory is `Unset`.)

### 5. Next Actions
1. **Migrate the public API compatibility rule into `AGENTS.md` and resolve the test-requirement conflict first** (overwriting now would temporarily lose the unique rule).
2. After updating `AGENTS.md`, review the diff and overwrite `.specify/memory/constitution.md` directly.
````

## Limitations

- Creating or editing `<sot-file>` itself and authoring feature specs (`spec.md`) are out of scope.
- Performs static reference extraction and consistency auditing without executing Spec Kit CLI commands or repository test suites.
- Output redaction is best-effort only and does not replace dedicated secret scanners such as `gitleaks`.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `<sot-file>` missing, empty, or template-only | Repository lacks persistent rules, or rules live in an alternate file (e.g., `docs/rules.md`) | Abort and return guidance only; ask the user to create/populate `<sot-file>` or specify the SoT path |
| Existing `constitution.md` has unique rules or conflicts | Rules were appended or changed directly inside `constitution.md` over time | Use Mode B's audit table and migration proposals; update `<sot-file>` first, then overwrite `constitution.md` |
| `/speckit-constitution` re-bloats the file | Command template expansion duplicated rules into `constitution.md` | Prefer direct save; if using the command, explicitly instruct it to keep the pointer structure and 60-line cap and update metadata only |
| Spec Kit slash-command prefix mismatch | Agents differ between `/speckit-` and `/speckit.` command syntax | Avoid hardcoding one prefix; instruct the user to adapt to their agent integration syntax |
