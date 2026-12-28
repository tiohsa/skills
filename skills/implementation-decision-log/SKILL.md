---
name: implementation-decision-log
description: Use when implementing from a spec or plan and runtime decisions must be logged in Markdown. Do not use for onboarding docs, plans, or changelogs.
metadata:
  author: "skills-maintainers"
  tags:
    - implementation
    - decision-log
    - documentation
    - specification
---

# Implementation Decision Log

## Purpose

Use this skill to keep implementation honest when code is supposed to follow a specification or plan. The goal is to preserve the difference between "what the source document said" and "what had to be decided while building it" so reviewers can see every assumption, compromise, and change instead of reconstructing them from code after the fact.

## Prerequisites

- A source specification, requirements document, design doc, issue, or explicit user plan to implement against.
- Write access to the target project repository to create and update the Markdown decision log (if unavailable, fall back to a chat-only Markdown preview).

## Instructions

### Guardrails

- **Sensitive Data Redaction**: Replace secrets, tokens, credentials, authenticated URLs, and PII with `<REDACTED>`. Never copy `.env` contents or raw secrets into tracked decision logs; scan all entries during the final sweep (Step 6).
- **No Silent Environment Changes**: Never auto-install missing tools or packages; report what is missing and provide manual instructions instead.
- **No Agent Config Directory Access**: Never read or reference agent-internal configuration directories; pass settings via explicit parameters or environment variables (use neutral paths such as `.agents/skills/<skill-name>/` when citing skill locations).
- **Repository Hygiene Boundaries**: Never edit `.gitignore`, overwrite unrelated files, or run `git commit` automatically without explicit user approval.
- **File-Write & Output-Language Boundaries**: Limit file writes to the decision log (plus user-requested implementation files). In read-only mode or when repository write access is unavailable, output the proposed decision log as a chat-only Markdown preview instead of writing to disk. Write the log in the user's language or the source document's language (defaulting to the active conversation language), and keep chat summaries in the user's language.
- **Bounded Interaction & Sweep Caps**: Ask at most 3 clarifying questions when critical context is missing. Perform 1 final decision sweep pass before finishing; flag any remaining uncertainties explicitly instead of looping.

### Activation Check

Proceed only when a decision log is explicitly requested or clearly implied by implementation from a source document or plan. Tiny mechanical edits do not need a decision log unless the user asks for one.

If the task seems to be a pre-implementation planning document, onboarding doc, simple changelog, or ordinary code explanation, use a more specific skill or normal workflow instead.

### Core Rule

Record every meaningful implementation-time decision that is not already explicit in the source document.

Meaningful decisions include:

- Filling a gap in the spec or plan.
- Choosing between plausible implementations.
- Interpreting ambiguous wording.
- Making a scope cut or deferring part of the requested behavior.
- Changing a plan because the codebase, tests, dependencies, or runtime made the original approach impractical.
- Adding behavior, validation, error handling, defaults, or UI states not named in the source.
- Accepting a limitation, risk, or validation gap.
- Preserving or adapting existing project conventions when the source document did not specify them.

If you are unsure whether something belongs in the log, include it briefly. A short logged decision is cheaper than an invisible assumption.

### Workflow

1. Identify the project root.
   - Prefer the current repository root.
   - If ambiguous, use the active workspace root and state that assumption briefly.

2. Identify the source document or plan being implemented.
   - Use the user-provided file, issue, prompt, or planning document.
   - If the task references a spec but no concrete file is available, treat the user's prompt as the source and note that in the log.
   - If critical scope or source details are missing, ask at most 3 clarifying questions before proceeding.

3. Create the decision log before making implementation edits.
   - Default path: `{project_root}/docs/implementation-decisions/`.
   - Default filename: `YYYY-MM-DD-short-task-slug.md`.
   - If a project already has a stronger local convention for decision records, follow it while preserving this skill's fields.
   - If the default path is ignored by version control or otherwise unsuitable, look for a tracked local convention first; otherwise keep the log at the default path (do not edit `.gitignore`) and mention the tracking limitation to the user before finishing.
   - If a file with that name exists, append `-2`, `-3`, etc.
   - If operating in read-only mode or without write access, prepare the log as a chat-only Markdown preview and note that no file was written.

4. Read [references/decision-log-template.md](references/decision-log-template.md) when creating or revising a decision log and use it as the canonical Markdown format.
   - Preserve the section order and all 11 fields of each `D-NNN` entry.
   - Replace every placeholder with task-specific content.
   - Translate the template's English headings and field labels to match the user's language or the source document's language (defaulting to the active conversation language).
   - Keep code symbols, file paths, command names, package names, API names, and quoted source text in their original spelling when that improves searchability.
   - Keep entries concise and chronological: many short entries are better than one polished summary that hides the sequence of decisions. When paired with a planning document, the plan records intended work before implementation while this log records what changed, emerged, or had to be decided during implementation.

5. While implementing, update the log whenever a qualifying decision happens.
   - Add entries as soon as practical after the decision, not only at the end.
   - Prefer append-only entries with timestamps or sequence numbers so the reasoning remains chronological.
   - Link each decision back to the source gap, ambiguity, or constraint that caused it.
   - Note whether the decision needs user review, is reversible, or was forced by constraints.

6. Before finishing, run 1 final decision sweep pass.
   - Compare the final code against the source document or plan.
   - Add any missed decisions, deviations, compromises, skipped items, or validation limits.
   - Scan every entry for secrets, tokens, `.env` values, credentials, authenticated URLs, or PII and replace any sensitive value with `<REDACTED>`.
   - Update the status and outcome fields.

7. Tell the user where the log file is (or deliver the chat-only preview) and summarize the most important decisions recorded.

### Decision Entry Standard

Each decision entry should be concrete enough for a future maintainer to answer:

- What was decided?
- Why was it necessary?
- What source text, missing requirement, or codebase constraint led to it?
- What alternatives were considered, if any?
- What is the impact or risk?
- Does the user need to approve or revisit it?

Avoid vague entries like "implemented in the usual way." Instead, write the specific judgment, such as "Used the existing `SettingsStore` persistence path rather than adding a new config file because the spec did not define storage and the project already centralizes user preferences there."

### Handling Spec Deviations

When the implementation differs from the source document:

- Mark it clearly as a deviation, not just a decision.
- Explain whether the deviation was required, chosen, or temporary.
- Record what would be needed to align fully with the original source.
- If the deviation changes user-visible behavior, pause and ask the user unless the requested implementation would otherwise be blocked and the user has authorized reasonable assumptions.

### Quality Bar

- Ground entries in observed code, source documents, tests, commands, or explicit user direction.
- Do not retroactively sanitize the log to make the implementation look more predetermined than it was.
- Make uncertainty visible. If a choice was made under incomplete information, say so.
- Distinguish decisions from simple progress notes.
- Include validation limits and skipped checks, not just successful tests.
- Keep the file in Markdown so it is reviewable in plain text and code review.

## Examples

```markdown
### D-001 Persist user preferences in existing SettingsStore

- Type: Spec gap
- Timing: During implementation
- Stated in source: Theme preferences must persist across user sessions.
- Missing or unspecified in source: Storage location and serialization format were not defined.
- Decision: Used the existing `SettingsStore` persistence path rather than adding a new config file.
- Rationale: Centralizes user preferences with the rest of the repository and avoids duplicate config handling.
- Alternatives considered: Creating a standalone JSON config file in the project root.
- Impact: Low; user-visible behavior matches the spec, maintainability stays consistent, and existing store tests cover persistence.
- Reversibility: High (isolated to the preference adapter).
- Constraint: Discretionary (aligns with existing repository convention).
- User review: Not needed
```

## Limitations

- Cannot automatically detect undocumented decisions without comparing the implementation against the source document.
- If the default log path (`{project_root}/docs/implementation-decisions/`) is gitignored, the log remains local unless an existing tracked convention path is used.
- Does not create or modify `.gitignore`, commit files, or install missing tools automatically.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| No concrete specification file exists for the task | The user provided requirements inline in the prompt or across chat messages | Treat the user's prompt as the source document and record that explicitly in the log header |
| Default log directory `{project_root}/docs/implementation-decisions/` is ignored by `.gitignore` | Repository ignore rules exclude `docs/` or local decision logs | Check for an existing tracked decision-record location first; do not edit `.gitignore`, keep the log at the default path, and report the tracking limitation before finishing |
| Read-only session or no write access to `{project_root}` | Sandbox, permissions, or user instruction restricts disk writes | Output the full decision log as a chat-only Markdown preview and clearly state that no file was written |
| Secret, token, `.env` value, or PII appears in a draft decision entry | Copied config snippet, command output, or error URL contained sensitive data | Replace every sensitive value with `<REDACTED>` during Step 6 before finishing |
