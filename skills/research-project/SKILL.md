---
name: research-project
description: Use when investigating or documenting an unfamiliar codebase under docs/ (リポジトリ調査・オンボーディング資料・構成整理). Do not use for planning docs, changelogs, or decision logs.
metadata:
  author: "agent-skills-installer"
  version: "1.0.0"
  tags:
    - documentation
    - onboarding
    - architecture
    - codebase-analysis
---

# Research Project

## Purpose

Investigate an unfamiliar repository and write durable project-understanding documentation under `docs/`. The output helps future developers understand what the project does, how it is structured, where important behavior lives, and what to inspect next.

## Prerequisites

- Read access to the target repository.
- Write access to `{project_root}/docs/` (including permission to create `docs/` if it does not exist).
- Optional: structural code search tools (e.g., symbol/call-graph tools) and text search tools for tracing behavior.

## Instructions

Follow these guardrails, workflow steps, and diagram rules when investigating a codebase and generating documentation under `docs/`.

### Scope & Guardrails

- **Secret protection**: Never read or output actual values from `.env`, private keys, certificates, or credential files. Document environment variables using key names only from `.env.example` or code references. Redact any accidentally encountered secret with `<REDACTED>`.
- **Exploration exclusions**: Do not scan `.git/`, `node_modules/`, `vendor/`, `dist/`, `build/`, lockfiles, generated code, or binaries unless explicitly requested.
- **Exploration budget**: Avoid full-repository file dumps. Map the skeleton first with `git ls-files` or structural search tools, then drill into the **top 3–5 core flows**.
- **Evidence & fact/inference separation**: Anchor every claim with `path` + symbol name (function, class, route, or command); `:line` is optional. Separate verified facts from inferences—label unverified conclusions as `[Inference]` and record them in `Risks, Gaps, And Open Questions`.
- **Unexecuted commands**: Mark every command that was not actually executed with `(unverified)`.
- **DRY with existing docs**: Do not duplicate accurate instructions already present in `README.md` or `AGENTS.md` (e.g., environment setup steps); link to them via relative links instead.
- **Output target & non-destructive refresh**:
  - Write the main artifact under `{project_root}/docs/` (default: `docs/project-understanding.md`).
  - If `docs/project-understanding.md` already exists, update it in place only when asked to update, refresh, revise, or regenerate it. First read the existing file and preserve human-added sections (such as `## Manual Notes (Preserved on Refresh)` or custom headings) while updating generated sections.
  - Otherwise (when creating a historical snapshot or when overwriting is not clearly requested), write `docs/project-understanding-YYYY-MM-DD.md`.
  - Write in the user's language by default. For Japanese requests, write prose in Japanese while preserving code symbols, file paths, commands, framework names, and API names in their original spelling.
- **Portability & non-scope**: Remain LLM- and tool-agnostic (do not assume any specific editor or assistant). Do not create planning docs, changelogs, or implementation decision logs unless requested separately.

### Workflow

1. **Identify the project root**
   - Prefer the current working directory when it contains `.git`, `docs/`, package/build files, or application entry points.
   - In a monorepo, use the user-specified package, app, or subproject as the root when named; otherwise choose the active workspace root and state the assumption.
   - Ask only when multiple plausible roots would change the output path or investigation scope.

2. **Build the repository map**
   - Respect exploration exclusions and budget (`git ls-files` / structural search first).
   - Read existing docs (`README*`, `docs/`, `AGENTS.md`), project manifests, and top-level layout to identify language, framework, package manager, scripts, and runtime.
   - Capture investigation metadata: Investigation Date (`YYYY-MM-DD`), Target Root, Commit Hash (`git rev-parse --short HEAD`, or `N/A` for non-Git repos), and Target Scope.

3. **Drill into core behavior (top 3–5 flows)**
   - Identify the product purpose or domain from docs, routes, commands, tests, and entry points.
   - Trace the top 3–5 flows across initialization, request/command handling, data persistence, authentication/authorization, background jobs, external integrations, error handling, and test strategy using file evidence.

4. **Write the Markdown document**
   - Use `references/project-understanding-template.md` as the starting structure.
   - **Template fallback**: If `references/project-understanding-template.md` is missing or unreadable, generate the document using this standard fallback structure: Investigation Metadata, Overview, Tech Stack, Architecture & Diagrams, Core Flows, Key Files & Symbols, Operations & Tests, Risks, Gaps, And Open Questions, and Manual Notes (Preserved on Refresh).
   - Apply all `### Scope & Guardrails` and `### Diagram Specification` rules (DRY relative links, `path` + symbol anchors, `(unverified)` command tags, and non-destructive refresh).

5. **Validate the artifact (Pass/Fail Gate)**
   Verify every item passes before finalizing:
   - [ ] Artifact exists under `docs/` and follows the naming rule (`project-understanding.md` for initial/refresh, `project-understanding-YYYY-MM-DD.md` for snapshots).
   - [ ] Header metadata includes Investigation Date, Target Root, and Commit Hash (`N/A` if non-Git).
   - [ ] Zero remaining template placeholders (`TODO`, `TBD`, bracketed placeholders, or blank rows/bullets).
   - [ ] Zero secret values, credentials, internal hostnames, or internal IPs in prose or diagrams.
   - [ ] All unexecuted commands are marked `(unverified)`.
   - [ ] All inferences are clearly separated from facts via `[Inference]` or `Risks, Gaps, And Open Questions`.
   - [ ] When refreshing an existing `docs/project-understanding.md`, human-added sections (e.g., `Manual Notes`) are preserved.
   - [ ] All diagrams satisfy `### Diagram Specification` (<= 3 diagrams, <= 15 nodes each, <= 2 `subgraph` nesting levels, double-quoted labels for Japanese/spaces/special chars, dashed `-.->` with `[Inference]` for inferred edges, no hardcoded `style`/`classDef`, and 1–3 evidence lines below each diagram).

6. **Report the result**
   - State the generated file path.
   - Summarize the Pass/Fail gate check results.
   - Surface unresolved questions or low-confidence areas briefly.

### Diagram Specification

Standardize all diagrams on Mermaid for Git diffability and portability.

#### Diagram Types & Selection Criteria (Max 3 per Document)

| Diagram Type | Mermaid Syntax | Inclusion Criteria |
| --- | --- | --- |
| **1. System / Module Architecture** | `flowchart TD` / `LR` | **Required.** Show external systems, databases, and dependency boundaries between major modules. |
| **2. Primary Request / Data Flow** | `sequenceDiagram` or `flowchart` | **Conditionally required.** Include when a primary flow crosses multiple layers from entry (HTTP/CLI/Event) to persistence or external integrations. |
| **3. State Transition / Lifecycle / Environment Boundary** | `stateDiagram-v2` or `flowchart` | **Optional.** Add only when async jobs, complex state transitions, or multi-environment boundaries are critical. |

#### Granularity & Readability Rules

- **Node limit**: Max **15 nodes** per diagram. Aggregate by layer or domain, or split into allowed diagram slots if exceeded.
- **Nesting limit**: Max **2 levels** of `subgraph` nesting.
- **Role separation**: Put only short concrete names (module or symbol names) in node labels; place detailed explanations in prose or bullet lists outside the diagram.

#### Fact, Inference & Secret Notation

- **Confirmed vs. inferred edges**:
  - Confirmed in code or config: solid arrow (`-->`).
  - Inferred or unverified path: dashed arrow (`-.->`) with `[Inference]` in the edge label, plus a corresponding entry in `Risks, Gaps, And Open Questions`.
- **Masking**: Never include connection strings, real hostnames, internal IPs, account IDs, or secret names. Replace them with abstract labels (e.g., `Primary DB`, `Auth Provider`, `External API`).
- **Evidence binding**: Immediately below each diagram, list the primary supporting files (`path` + symbol name) in 1–3 lines.

#### Mermaid Syntax Safety

- **Mandatory quoting**: Always wrap node labels containing Japanese characters, spaces, or special characters (`/`, `:`, `(`, `)`, `-`, etc.) in double quotes (e.g., `Api["HTTP Router (/v1)"]`).
- **No hardcoded styling**: Do not use `style` or `classDef` color overrides, which break readability across light and dark viewers.
- **Code fence**: Always enclose diagrams in ` ```mermaid ` fences.

### Investigation Prompts

Use these questions to guide the research (do not paste them verbatim into the final document unless useful):

- What problem does this project solve, and for whom?
- What are the main runtime entry points?
- What are the primary modules, bounded contexts, or layers?
- How does data flow through the system?
- Where are external systems called?
- How are configuration, secrets, and environments handled (key names only)?
- How are errors, retries, logging, and observability handled?
- How is behavior verified through tests, fixtures, or examples?
- What should a new developer read or run first?
- What is unclear, risky, outdated, or missing from the current documentation?

## Examples

**New onboarding document**
```text
Input:  "Investigate this repository and summarize its architecture for new developers."
Action: Inspect README/manifests/entry points within budget -> write docs/project-understanding.md
        with metadata header, path + symbol anchors, <= 3 Mermaid diagrams, and Pass/Fail validation.
```

**Non-destructive refresh**
```text
Input:  "Update docs/project-understanding.md to match the latest codebase."
Action: Read existing docs/project-understanding.md -> preserve ## Manual Notes (Preserved on Refresh)
        and custom sections -> update generated sections and Commit Hash -> validate Pass/Fail gate.
```

**Historical snapshot**
```text
Input:  "Create a new investigation snapshot without overwriting the existing doc."
Action: Write docs/project-understanding-YYYY-MM-DD.md with current metadata and validated diagrams.
```

## Limitations

- Guide-only skill: does not execute application code or run full test suites unless explicitly requested; unexecuted commands must carry `(unverified)`.
- Scope is limited to Markdown project-understanding documentation under `docs/`; excludes CI SVG/PNG rendering pipelines, PlantUML/D2/image generation, planning docs, changelogs, and decision logs.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `references/project-understanding-template.md` is missing or unreadable | Template file absent or inaccessible in skill directory | Use the standard fallback structure (Investigation Metadata, Overview, Tech Stack, Architecture & Diagrams, Core Flows, Key Files & Symbols, Operations & Tests, Risks, Gaps, And Open Questions, Manual Notes) |
| Huge repository or monorepo slows exploration | Scanning all directories hits token/time limits | Rely on `git ls-files` and structural search to map top-level layout, enforce exclusion paths, and scope to the target package and top 3–5 core flows |
| Zero-documentation legacy codebase | No `README*` or design notes exist to explain domain intent | Derive structure from entry points, manifests, routes, and tests; mark unconfirmed intent with `[Inference]` and list gaps in `Risks, Gaps, And Open Questions` |
| Mermaid diagram exceeds 15 nodes or 2 `subgraph` levels | Too many fine-grained files/functions placed in one diagram | Group nodes by layer/domain, move detailed prose outside the diagram, or split flow detail into the conditional `sequenceDiagram` slot |
