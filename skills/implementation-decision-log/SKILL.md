---
name: implementation-decision-log
description: Use when implementing from a spec, design doc, or plan and runtime decisions must be logged in Markdown (e.g., 仕様書通りに実装, 意思決定を記録). Do not use for pre-implementation plans or changelogs.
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
- Write access to the target project repository to create and update the Markdown decision log.

## Activation Check

Proceed only when a decision log is explicitly requested or clearly implied by implementation from a source document or plan. Tiny mechanical edits do not need a decision log unless the user asks for one.

If the task seems to be a pre-implementation planning document, simple changelog, or ordinary code explanation, use a more specific skill or normal workflow instead.

## Core Rule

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

## Instructions

### Workflow

1. Identify the project root.
   - Prefer the current repository root.
   - If ambiguous, use the active workspace root and state that assumption briefly.

2. Identify the source document or plan being implemented.
   - Use the user-provided file, issue, prompt, or planning document.
   - If the task references a spec but no concrete file is available, treat the user's prompt as the source and note that in the log.

3. Create the decision log before making implementation edits.
   - Default path: `{project_root}/docs/implementation-decisions/`.
   - Default filename: `YYYY-MM-DD-short-task-slug.md`.
   - If a project already has a stronger local convention for decision records, follow it while preserving this skill's fields.
   - If the default path is ignored by version control or otherwise unsuitable, look for a tracked local convention first; otherwise keep the log at the default path and mention the tracking limitation to the user before finishing.
   - If a file with that name exists, append `-2`, `-3`, etc.

4. Read `references/decision-log-template.md` from this skill directory and use it as the starting point.
   - Preserve the section order and metadata fields.
   - Replace every placeholder with task-specific content.
   - Write the log in the user's language or the source document's language. If unclear, match the active conversation language.
   - Keep code symbols, file paths, command names, package names, API names, and quoted source text in their original spelling when that improves searchability.

5. While implementing, update the log whenever a qualifying decision happens.
   - Add entries as soon as practical after the decision, not only at the end.
   - Prefer append-only entries with timestamps or sequence numbers so the reasoning remains chronological.
   - Link each decision back to the source gap, ambiguity, or constraint that caused it.
   - Note whether the decision needs user review, is reversible, or was forced by constraints.

6. Before finishing, do a decision sweep.
   - Compare the final code against the source document or plan.
   - Add any missed decisions, deviations, compromises, skipped items, or validation limits.
   - Update the status and outcome fields.

7. Tell the user where the log file is and mention the most important decisions recorded.

## Decision Entry Standard

Each decision entry should be concrete enough for a future maintainer to answer:

- What was decided?
- Why was it necessary?
- What source text, missing requirement, or codebase constraint led to it?
- What alternatives were considered, if any?
- What is the impact or risk?
- Does the user need to approve or revisit it?

Avoid vague entries like "implemented in the usual way." Instead, write the specific judgment, such as "Used the existing `SettingsStore` persistence path rather than adding a new config file because the spec did not define storage and the project already centralizes user preferences there."

## Handling Spec Deviations

When the implementation differs from the source document:

- Mark it clearly as a deviation, not just a decision.
- Explain whether the deviation was required, chosen, or temporary.
- Record what would be needed to align fully with the original source.
- If the deviation changes user-visible behavior, pause and ask the user unless the requested implementation would otherwise be blocked and the user has authorized reasonable assumptions.

## Template Use

Use `references/decision-log-template.md` as the canonical Markdown format. Keep the generated document concise but complete: many short entries are better than one polished summary that hides the sequence of decisions.

If the task also uses a planning document, the decision log should complement it. The planning document records intended work before implementation; this log records what changed, emerged, or had to be decided during implementation.

## Examples

```markdown
### Decision 001: Persist user preferences in existing SettingsStore
- **Type**: Spec gap
- **Context**: The specification required saving theme preferences across sessions but did not specify a storage mechanism.
- **Decision**: Used the existing `SettingsStore` persistence path rather than adding a new config file.
- **Alternatives considered**: Creating a standalone JSON config file in the user home directory.
- **Impact / Risk**: Low; aligns with existing project conventions and avoids duplicate config handling.
- **Review needed**: No (reversible).
```

## Limitations

- Cannot automatically detect undocumented decisions without comparing the implementation against the source document.
- If the default log path (`{project_root}/docs/implementation-decisions/`) is gitignored, the log will remain local unless a tracked path is used.

## Troubleshooting

- **Error**: No concrete specification file exists for the task.
  - **Cause**: The user provided requirements inline in the prompt or across chat messages.
  - **Solution**: Treat the user's prompt as the source document and record that explicitly in the log header.
- **Error**: Default log directory `{project_root}/docs/implementation-decisions/` is ignored by `.gitignore`.
  - **Cause**: Repository ignore rules exclude `docs/` or local decision logs.
  - **Solution**: Check for an existing tracked decision-record location first; otherwise keep the log at the default path and inform the user of the tracking limitation before finishing.

## Quality Bar

- Ground entries in observed code, source documents, tests, commands, or explicit user direction.
- Do not retroactively sanitize the log to make the implementation look more predetermined than it was.
- Make uncertainty visible. If a choice was made under incomplete information, say so.
- Distinguish decisions from simple progress notes.
- Include validation limits and skipped checks, not just successful tests.
- Keep the file in Markdown so it is reviewable in plain text and code review.
