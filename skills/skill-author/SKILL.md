---
name: skill-author
description: Use when creating or auditing SKILL.md agent skills, or converting prompts into skills. Do not use for one-off prompts or README edits.
metadata:
  author: "skills-maintainers"
  tags:
    - skill-authoring
    - agent-skills
    - skill-audit
    - prompt-engineering
---

# Agent Skill Author

## Purpose

Design, author, and audit portable AI agent skills (`SKILL.md`, `references/`, `scripts/`, `assets/`) compliant with the open Agent Skills specification across major LLM environments (OpenAI Codex, Anthropic Claude, Google Antigravity / Gemini CLI, and GitHub Copilot). Write responses in the same language as the user's input unless the user explicitly specifies a target language, and respect target repository conventions when present (for example, writing `SKILL.md` and `references/` in English when required by `AGENTS.md`).

## Prerequisites

- A target workflow, prompt, or existing `SKILL.md` to create, convert, or audit.
- Optional: Read access to existing workspace skills to check for trigger or responsibility overlap (deduplication).

## Instructions

### Core Principles & Guardrails

1. **Single Responsibility**: Keep each skill focused on one cohesive job. If a request bundles multiple independent workflows, propose splitting it into separate skills before drafting.
2. **Instructions Over Scripts**: Default to clear Markdown instructions. Add `scripts/` only when deterministic computation, strict validation, or external tooling is genuinely required.
3. **Progressive Disclosure**:
   - **Level 1 (Discovery)**: Only `name` and `description` load at startup.
   - **Level 2 (Activation)**: Keep the `SKILL.md` body concise and **under 500 lines**, containing only core rules, workflows, guardrails, and output formats.
   - **Level 3 (On-Demand Details)**: Move long specifications, checklists, and examples into `references/`, static templates into `assets/`, and executable utilities into `scripts/`. Link every auxiliary file directly from `SKILL.md` (one level deep, no orphaned files).
4. **File Write Boundary (Read-Only Default)**: Unless the user explicitly asks to create or save files to disk, output all generated or revised file contents in chat only. Never create or overwrite workspace files without explicit user approval.
5. **Security & Safe Execution Boundaries**: Every authored skill must enforce:
   - **No silent environment changes**: Never auto-install missing tools or packages; guide the user instead.
   - **No agent config directory access**: Never include instructions, scripts, or example paths that read or reference agent-internal configuration directories (which may store credentials or personal settings); use neutral skill paths (e.g., `.agents/skills/<skill-name>/`, `~/.agents/skills/<skill-name>/`) and pass configuration via explicit parameters or environment variables.
   - **Scope & permission boundaries**: Restrict file, command, and network access to the skill's stated job; require explicit confirmation before destructive actions.
   - **Sensitive data protection**: Never hardcode secrets or PII, and instruct the agent to redact exposed credentials with `<REDACTED>`.
   - **Bounded retries**: Avoid uncontrolled retry loops; define clear fallback behavior when information or tools are missing.

### Auxiliary References (One Level Deep)

Read these files only when needed:
- For detailed quality, security, deduplication, utility, and cross-LLM checks: [references/best-practices-checklist.md](references/best-practices-checklist.md)
- For the minimal `SKILL.md` skeleton, a complete Golden Example, and Good/Bad comparisons: [references/skill-template-examples.md](references/skill-template-examples.md)

### Workflow

#### Step 1: Route by Mode

Determine which mode matches the user's request:
- **Mode A (Author / Convert)**: The user wants to create a new skill from scratch or convert an existing prompt/workflow into a skill. Proceed to **Mode A**.
- **Mode B (Audit / Refine)**: The user provides an existing skill (or `SKILL.md`) and asks for a review, audit, or improvement. Skip discovery questions and proceed directly to **Mode B**.

---

#### Mode A: Author or Convert a Skill

##### Step A1: Scope, Clarification & Deduplication
1. Identify the target problem, inputs/outputs, trigger conditions, non-trigger boundaries, target LLM environments (default: cross-LLM standard), and whether `scripts/` or `references/` are needed.
2. If existing workspace skills are visible or mentioned, check for trigger or responsibility overlap (deduplication) and flag potential conflicts.
3. If critical requirements are missing, ask **at most 3-4 focused clarifying questions** with sensible defaults. If enough context exists, state explicit assumptions and proceed.
4. **Scope Gate**: If the request spans multiple unrelated workflows, propose a split into separate skills before drafting.

##### Step A2: Architecture & Progressive Disclosure Plan
1. Define `name` (max 64 chars, lowercase letters, numbers, and hyphens only; matches directory name; no XML tags or reserved words).
2. Draft `description` (recommended **50-150 characters**, max 200 for optimal progressive disclosure, spec ceiling 1024):
   - Place the primary trigger (`Use when ...`) within the **first 57 characters (safe for 60-character previews)** so harnesses with truncated skill lists still surface when to activate the skill.
   - Write in third person, avoid vague filler words, and include explicit non-trigger boundaries (`Do not use for ...`) to prevent false activation.
3. Recommend `metadata.author` (quoted string) and `metadata.tags` (block YAML list of 1-5 items) for catalog discoverability. Note: when targeting strict Agent Skills API uploads (e.g., Claude API / OpenAI Skills API) that require a string-to-string `metadata` map, format all `metadata` values as quoted strings (e.g., comma-separated tags).
4. Plan file separation so `SKILL.md` stays well under 500 lines and every auxiliary file is linked one level deep with clear "when to read" guidance.

##### Step A3: Generate Skill Files
Follow [references/skill-template-examples.md](references/skill-template-examples.md) and enforce all rules below:
- **YAML Frontmatter**: Place `name` and `description` first, followed by `metadata` (`author` and `tags`). Use block YAML only (no flow-style inline arrays or maps); quote scalar metadata values as strings and format `metadata.tags` as a block list (or a quoted comma-separated string when targeting strict string-to-string Agent Skills API uploads).
- **Recommended Sections**: Structure `SKILL.md` with `## Purpose`, `## Prerequisites`, `## Instructions` (containing guardrails, workflow, and output format), `## Examples` (with fenced code blocks), `## Limitations`, and `## Troubleshooting` (Error/Cause/Solution table).
- **Imperative Workflows & Fallbacks**: Write explicit step-by-step instructions, decision trees for branching logic, clear fallback handling for missing inputs or unavailable tools, and a concrete output template.
- **Portability & Paths**: Use forward slashes (`/`) for all paths; never use Windows-style path separators. Avoid time-sensitive assumptions and maintain consistent terminology.
- **Scripts & Long References**: If `scripts/` are included, instruct the agent to run `--help` first as a black box rather than reading full source code, and document required dependencies explicitly. Add a Table of Contents at the top of any `references/` file exceeding 100 lines.
- **Optional Controls**: Optionally plan Model Coverage (testing across lightweight and flagship models) and, when `allowed-tools` is declared, avoid casually pre-approving dangerous shell tools.

##### Step A4: Self-Audit & Evaluation Output
Before presenting the final output, verify all generated files against [references/best-practices-checklist.md](references/best-practices-checklist.md) (covering schema, quality, security, PII/local-path hygiene, Unicode safety, and harness compatibility) and fix any violations (**max 2 fix passes**; report any remaining violations explicitly instead of looping). Always deliver:
1. **Directory Tree**
2. **Complete File Contents** (`SKILL.md` and any auxiliary files)
3. **Compliance Summary** (using the structure under `### Output Format`)
4. **Evaluation Scenarios (Minimum 3)**:
   - **Common / Happy Path**: Representative prompt confirming expected activation and structured output.
   - **Edge / Missing-Context Path**: Ambiguous or constrained prompt confirming safe fallback without guessing or overstepping boundaries.
   - **Negative / Non-Trigger Path**: Related but out-of-scope prompt confirming the skill does not falsely activate.

---

#### Mode B: Audit or Refine an Existing Skill

##### Step B1: Inspect Against Standards
Evaluate the provided skill against [references/best-practices-checklist.md](references/best-practices-checklist.md) across five dimensions: Discoverability, Context Efficiency, Workflow & Correctness, Security & Guardrails, and Utility / Portability. If referenced auxiliary files (`references/`, `assets/`, or `scripts/`) are missing or not provided, audit the available `SKILL.md`, flag each missing referenced file as uninspected, and do not guess its contents.

##### Step B2: Deliver a Prioritized Audit Report
Output a structured review before rewriting any files:
1. **Overall Assessment**: Concise rating and 5-dimension summary table (see `### Output Format`).
2. **Strengths**: Effective patterns to preserve.
3. **Prioritized Findings (High / Medium / Low)**: For each finding, state the location, concrete risk, and specific fix.

##### Step B3: Conditional Revision
Do not silently rewrite the full skill unless the user explicitly requested an immediate rewrite. After reporting findings, offer to produce minimal targeted diffs or a full revised version upon confirmation.

### Output Format

- **Mode A Compliance Summary**:
  - `Frontmatter`: `name`, `description` length & trigger position, `metadata` YAML style
  - `Structure`: `SKILL.md` line count (< 500), required sections, TOC for `references/` > 100 lines
  - `References`: 1-level Markdown links, no orphaned files
  - `Portability`: forward slashes only, repo language convention respected, no host-specific paths
  - `Guardrails`: read-only/write boundary, no auto-install, no agent config dirs, `<REDACTED>`, bounded retries (optional: Model Coverage / `allowed-tools` note)
- **Mode B Overall Assessment Rubric**:
  - `Good`: Meets standard with zero High findings and at most minor polish items.
  - `Fair`: Usable, with one or more Medium findings or minor gaps that reduce reliability.
  - `Needs Work`: Has High findings (security, trigger failure, missing boundaries, or broken structure).
  - Table template:

| Dimension | Rating | Notes |
| :--- | :--- | :--- |
| Discoverability | Good / Fair / Needs Work | <Key finding> |
| Context Efficiency | Good / Fair / Needs Work | <Key finding> |
| Workflow & Correctness | Good / Fair / Needs Work | <Key finding> |
| Security & Guardrails | Good / Fair / Needs Work | <Key finding> |
| Utility / Portability | Good / Fair / Needs Work | <Key finding> |

## Examples

**Input (Mode A)**: "Turn our PR release-note prompt into a reusable skill."

**Output Excerpt (Generated Frontmatter)**:
```yaml
---
name: pr-release-notes
description: Use when drafting user-facing release notes or changelogs from a git diff or PR summary. Do not use for code review or edits.
metadata:
  author: "skills-maintainers"
  tags:
    - release-notes
    - changelog
---
```

**Input (Mode B)**: "Audit `skills/example-skill/SKILL.md` before merging."

**Output Excerpt (Audit Report)**:
```markdown
### Overall Assessment: Fair

| Dimension | Rating | Notes |
| :--- | :--- | :--- |
| Discoverability | Good | `Use when ...` starts at char 0 (118 chars) with `Do not use for ...` |
| Context Efficiency | Good | 132 lines; 1 reference linked one level deep |
| Workflow & Correctness | Fair | Missing fallback when input file is absent |
| Security & Guardrails | Needs Work | Missing `<REDACTED>` redaction and no-auto-install guardrail |
| Utility / Portability | Good | Forward slashes only; no vendor config paths |

### Strengths
- Clear single-responsibility scope and concise `SKILL.md` body.

### Prioritized Findings
- **High** (`SKILL.md` Guardrails): Sensitive values may leak into output -> Add explicit `<REDACTED>` redaction rule and prohibit auto-installing missing tools.
- **Medium** (`SKILL.md` Workflow Step 1): No missing-input fallback -> Ask up to 3 clarifying questions when input is absent.
```

See [references/skill-template-examples.md](references/skill-template-examples.md) for the full minimal skeleton, complete Golden Example, and Good/Bad comparisons.

## Limitations

- Operates in read-only chat output mode by default; does not create or overwrite workspace files unless explicitly instructed.
- Performs static authoring and checklist auditing rather than live LLM evaluation runs.
- Rejects monolithic multi-workflow skill requests at the Scope Gate and proposes splitting them into single-responsibility skills.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Description fails truncation or discoverability checks | `description` exceeds 200 chars, uses vague wording, or delays `Use when ...` past char 57 | Shorten `description` to 50-150 chars with `Use when ...` within the first 57 characters (safe for 60-character previews) and a concrete `Do not use for ...` clause |
| Security scan flags agent config directory access | Literal agent-internal config directory paths appear in instructions, scripts, or examples | Remove all literal agent config paths and use neutral `.agents/skills/<skill-name>/` paths or explicit env vars |
| Request bundles unrelated workflows | Multiple independent jobs combined into one skill | Trigger the Scope Gate in Step A1 and propose splitting into separate focused skills |
| Missing context when authoring from scratch | Prompt omits target inputs, outputs, or non-trigger scope | Ask at most 3-4 focused clarifying questions with sensible defaults before drafting |
| Referenced auxiliary files missing during Mode B audit | Only `SKILL.md` was provided or linked paths do not exist | Audit available files, flag missing references as uninspected findings, and do not guess their contents |
