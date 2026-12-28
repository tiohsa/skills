# Agent Skill Best Practices Checklist

## Table of Contents
1. [YAML Frontmatter & Discoverability](#1-yaml-frontmatter--discoverability)
2. [Structure & Context Efficiency](#2-structure--context-efficiency)
3. [Instruction Quality, Workflows & Error Handling](#3-instruction-quality-workflows--error-handling)
4. [Scripts & Security Guardrails](#4-scripts--security-guardrails)
5. [Deduplication, Utility & Testing](#5-deduplication-utility--testing)
6. [Cross-LLM Compatibility Notes](#6-cross-llm-compatibility-notes)

---

## 1. YAML Frontmatter & Discoverability
- [ ] `name` is at most 64 characters, uses only lowercase letters, numbers, and hyphens (`-`), and matches the skill folder name.
- [ ] Neither `name` nor `description` contains XML tags or reserved words.
- [ ] `description` is concise (recommended 50-150 characters, target <= 200 characters; hard spec limit 1024), avoids vague filler words, and states what the skill does, when to use it, and when not to use it in third person.
- [ ] `description` places the trigger (`Use when ...`) within the **first 57 characters (safe for 60-character previews)** so harnesses with truncated skill lists surface activation criteria immediately.
- [ ] Frontmatter remains clear even if an agent truncates the initial skills list under a tight discovery budget (e.g., 2% context / ~8,000-character list cap).
- [ ] YAML uses block syntax only (no inline bracket or brace flow collections); `metadata.author` is a quoted string and `metadata.tags` is a block list of 1-5 categorization items (or a quoted comma-separated string when targeting strict string-to-string Agent Skills API uploads).

## 2. Structure & Context Efficiency
- [ ] The skill follows Single Responsibility (one cohesive job, not a monolithic "do everything" skill).
- [ ] The `SKILL.md` body is strictly under **500 lines**.
- [ ] Detailed specs, long checklists, and extended examples live in `references/`; static templates live in `assets/`.
- [ ] All file references from `SKILL.md` are **one level deep** (no deeply nested reference chains).
- [ ] Every auxiliary file in `references/`, `assets/`, or `scripts/` is explicitly linked from `SKILL.md` with guidance on when to read or run it (no orphaned files).
- [ ] Any reference file over 100 lines starts with a Table of Contents.
- [ ] All file paths use forward slashes (`/`); no Windows-style path separators appear anywhere.

## 3. Instruction Quality, Workflows & Error Handling
- [ ] Recommended top-level sections are present: `## Purpose`, `## Prerequisites`, `## Instructions` (or `## Usage`), `## Examples` (with fenced code blocks), `## Limitations`, and `## Troubleshooting` (`Error / Symptom | Cause | Solution`).
- [ ] Steps are written in imperative form with explicit inputs, processing steps, verification gates, and outputs.
- [ ] Complex choices include clear decision trees or mode routing rather than open-ended option lists.
- [ ] Output formats are templated, and concrete examples (Few-Shot / Golden Examples) are provided to reduce variance across models.
- [ ] Fallback behavior is explicitly defined for missing user information, unavailable tools, or environment constraints.
- [ ] A self-verification step or feedback loop is built into the workflow before final output.
- [ ] Terminology is consistent throughout, and no time-sensitive assumptions are embedded in active instructions.
- [ ] File write boundaries (chat-only output vs. explicit disk edits) and output language behavior are explicitly defined.

## 4. Scripts & Security Guardrails
- [ ] Scripts are omitted when plain Markdown instructions are sufficient.
- [ ] When `scripts/` are included, `SKILL.md` instructs the agent to invoke `--help` first as a black box instead of reading the full script source.
- [ ] Scripts solve problems deterministically with explicit, helpful error handling and no unexplained magic constants.
- [ ] Required packages and external tools are explicitly documented without assuming they are pre-installed; automatic installation is prohibited.
- [ ] Destructive operations (deletions, force overwrites, external mutations) require explicit human confirmation.
- [ ] Permission boundaries restrict file, command, and network access to the skill's stated scope; when `allowed-tools` is declared (optional), dangerous shell tools are not casually pre-approved.
- [ ] Never read, reference, or instruct access to agent-internal configuration directories (which may contain API keys or personal settings); pass configuration explicitly via parameters or environment variables.
- [ ] No hardcoded secrets, PII, or host-specific local absolute paths (e.g., paths containing usernames) exist in any file, and outputs redact sensitive values with `<REDACTED>`.
- [ ] No invisible, zero-width, or bidirectional (bidi) Unicode smuggling characters exist in any skill file.
- [ ] Retry or exploration loops have explicit stop conditions to prevent uncontrolled agent behavior.

## 5. Deduplication, Utility & Testing
- [ ] **Deduplication**: Guidance and trigger scope do not duplicate or conflict with existing skills in the target catalog.
- [ ] **Utility vs. Baseline**: The skill delivers measurable value over a no-skill baseline (higher correctness, fewer wasted steps, or lower token usage) rather than adding unnecessary overhead.
- [ ] **Evaluation Suite**: At least three test scenarios exist (common functional task, edge/missing-context task, and negative/non-trigger task).
- [ ] **Model Coverage (optional / when applicable)**: Behavior is planned to be tested across both lightweight and flagship models to catch under-specification.

## 6. Cross-LLM Compatibility Notes
- **OpenAI Codex / GitHub Copilot**:
  - Add `agents/openai.yaml` only when custom UI metadata, `allow_implicit_invocation`, or tool dependencies are needed.
  - Package related skills as a Plugin for team-wide distribution.
- **Anthropic Claude**:
  - Prioritize strict context economy by offloading long examples and domain rules to `references/`.
  - For Claude.ai or Skills API uploads, keep frontmatter strictly to standard fields and ensure core intent fits within 200 characters.
- **Google Antigravity / Gemini CLI**:
  - Place workspace skills under `.agents/skills/<skill-name>/` and personal skills in the environment's global skills directory (e.g., `~/.agents/skills/<skill-name>/`).
  - Always include black-box `--help` execution instructions for bundled scripts.
- **Harnesses with ~60-character description previews (e.g., Hermes)**:
  - Place the activation trigger (`Use when ...`) within the first 57 characters (safe for 60-character previews) of `description`.
