---
name: research-project
description: Use when documenting an unfamiliar codebase under docs/. Do not use for read-only Q&A, planning docs, changelogs, or decision logs.
metadata:
  author: "skills-maintainers"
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

- **Secret protection**: Never read or output actual values from `.env`, `.env.*` (except committed example/template files such as `.env.example` containing no real values), private keys, certificates, or credential files. Document environment variables using key names only from example files or code references. Redact any accidentally encountered secret, credential, or PII with `<REDACTED>`.
- **No auto-installation**: Never auto-install missing tools, packages, or runtimes while inspecting or documenting a repository.
- **Exploration exclusions**: Do not scan `.git/`, `node_modules/`, `vendor/`, `dist/`, `build/`, lockfiles, generated code, or binaries unless explicitly requested. Never traverse home-level directories, agent-internal state directories, or vendor-specific agent configuration directories.
- **Exploration budget & stop cap**: Avoid full-repository file dumps. Map the skeleton first with `git ls-files` or structural search tools, then drill into the **top 3–5 core flows**. Stop and ask (or report the gap) rather than looping if the root remains ambiguous across multiple candidates or key files are unreadable.
- **Evidence & fact/inference separation**: Anchor every claim with `path` + symbol name (function, class, route, or command); `:line` is optional. Separate verified facts from inferences—label unverified conclusions as `[Inference]` and record them in `Risks, Gaps, And Open Questions`.
- **Unexecuted commands**: Mark every command that was not actually executed with `(unverified)`.
- **DRY with existing docs**: Do not duplicate accurate instructions already present in `README.md` or `AGENTS.md` (e.g., environment setup steps); link to them via relative links instead.
- **Output target & non-destructive refresh**:
  - Write the main artifact under `{project_root}/docs/` (default: `docs/project-understanding.md`).
  - If `docs/project-understanding.md` already exists, update it in place only when asked to update, refresh, revise, or regenerate it. Before overwriting in place, check `git status` (warn if uncommitted changes exist; in non-git environments, ask for manual backup confirmation), read the existing file, and preserve human-added sections (such as `## Manual Notes (Preserved on Refresh)` or custom headings) while updating generated sections.
  - Otherwise (when creating a historical snapshot or when overwriting is not clearly requested), write `docs/project-understanding-YYYY-MM-DD.md`. If a snapshot for the same date already exists, append `-2` (or `-HHMM`) to avoid overwriting (e.g., `docs/project-understanding-YYYY-MM-DD-2.md`).
  - Write in the user's language by default (unless explicitly overridden). For Japanese requests, write prose in Japanese while preserving code symbols, file paths, commands, framework names, and API names in their original spelling.
- **Portability & non-scope**: Remain LLM- and tool-agnostic (do not assume any specific editor or assistant). Do not create planning docs, changelogs, or implementation decision logs unless requested separately.

### Workflow

1. **Identify the project root**
   - Prefer the current working directory when it contains `.git`, `docs/`, package/build files, or application entry points.
   - In a monorepo, use the user-specified package, app, or subproject as the root when named; otherwise choose the active workspace root and state the assumption.
   - Ask only when multiple plausible roots would change the output path or investigation scope.

2. **Build the repository map**
   - Respect exploration exclusions and budget (`git ls-files` / structural search first).
   - Read existing docs (`README*`, `AGENTS.md`, and under `docs/` only the index/`README` plus up to 3–5 relevant architecture or overview docs), project manifests, and top-level layout to identify language, framework, package manager, scripts, and runtime.
   - Capture investigation metadata: Investigation Date (`YYYY-MM-DD`), Target Root, Commit Hash (`git rev-parse --short HEAD`, or `N/A` for non-Git repos), and Target Scope.

3. **Drill into core behavior (top 3–5 flows)**
   - Identify the product purpose or domain from docs, routes, commands, tests, and entry points.
   - Trace the top 3–5 flows across initialization, request/command handling, data persistence, authentication/authorization, background jobs, external integrations, error handling, and test strategy using file evidence.

4. **Write the Markdown document**
   - Read [references/project-understanding-template.md](references/project-understanding-template.md) when drafting the document as the starting structure.
   - **Template fallback**: If [references/project-understanding-template.md](references/project-understanding-template.md) is missing or unreadable, generate the document using the Investigation Metadata table (`Investigation Date`, `Target Root`, `Commit Hash`, `Target Scope`) followed by these 12 headings: `Summary`, `Quick Start For New Contributors`, `Technology Stack`, `Repository Structure`, `Architecture & Diagrams`, `Main Workflows`, `Key Files And Symbols`, `Configuration And Operations`, `Testing Strategy`, `Risks, Gaps, And Open Questions`, `Suggested Reading Order`, and `Manual Notes (Preserved on Refresh)`.
   - Apply all `### Scope & Guardrails` and `### Diagram Specification` rules (DRY relative links, `path` + symbol anchors, `(unverified)` command tags, and non-destructive refresh).

5. **Validate the artifact (Pass/Fail Gate)**
   Verify every item passes before finalizing:
   - [ ] Artifact exists under `docs/` and follows the naming rule (`project-understanding.md` for initial/refresh, `project-understanding-YYYY-MM-DD.md` or `-2`/`-HHMM` suffix for snapshots).
   - [ ] Header metadata includes Investigation Date, Target Root, Commit Hash (`N/A` if non-Git), and Target Scope.
   - [ ] Zero remaining template placeholders (`TODO`, `TBD`, bracketed placeholders — keep intentional `[Inference]` tags — or blank rows/bullets), and all template guidance comments/blockquotes are removed.
   - [ ] Zero secret values, credentials, PII, internal hostnames, or internal IPs in prose or diagrams (`<REDACTED>` applied where needed).
   - [ ] Existing accurate instructions in `README.md` or `AGENTS.md` are linked relatively instead of duplicated (DRY).
   - [ ] All unexecuted commands are marked `(unverified)`.
   - [ ] All inferences are clearly separated from facts via `[Inference]` or `Risks, Gaps, And Open Questions`.
   - [ ] When refreshing an existing `docs/project-understanding.md`, `git status` was checked and human-added sections (e.g., `Manual Notes (Preserved on Refresh)`) are preserved.
   - [ ] All diagrams satisfy `### Diagram Specification` (`<= 3` diagrams, `<= 15` nodes each, `<= 2` `subgraph` nesting levels, double-quoted labels for `flowchart`/`stateDiagram-v2` only — unquoted `sequenceDiagram` participants/messages — dashed `-.->` with `[Inference]` for inferred edges, no hardcoded `style`/`classDef`, and 1–3 evidence lines below each diagram).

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
- **Masking**: Never include connection strings, real hostnames, internal IPs, account IDs, or internal vault/secret resource names or secret values. Replace them with abstract labels (e.g., `Primary DB`, `Auth Provider`, `External API`).
- **Evidence binding**: Immediately below each diagram, list the primary supporting files (`path` + symbol name) in 1–3 lines.

#### Mermaid Syntax Safety

- **Mandatory quoting (`flowchart` / `stateDiagram-v2`)**: Always wrap `flowchart` node labels and `stateDiagram-v2` descriptions containing Japanese characters, spaces, or special characters (`/`, `:`, `(`, `)`, `-`, etc.) in double quotes (e.g., `Api["HTTP Router (/v1)"]`). Do **not** wrap `sequenceDiagram` participant aliases or message labels in quotes (quotes render literally in `sequenceDiagram`).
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

**Sample output excerpt (`docs/project-understanding.md`)**
````markdown
# Sample API Project Understanding

| Field | Value |
|---|---|
| Investigation Date | `2026-12-28` |
| Target Root | `.` |
| Commit Hash | `a1b2c3d` |
| Target Scope | Full repository |

## Summary
- Purpose: REST API for order processing.
- Primary users or use cases: Internal web dashboard and webhook callers.
- Current confidence: High for routing and storage; `[Inference]` on retry backoff behavior.

## Architecture & Diagrams
```mermaid
flowchart TD
  Caller["HTTP Caller"] --> Router["API Router (/v1)"]
  Router --> Service["OrderService"]
  Service --> DB["Primary DB"]
```
**Evidence:**
- `src/server.ts` (`createRouter`)
- `src/orders/service.ts` (`OrderService`)
````

**Non-destructive refresh**
```text
Input:  "Update docs/project-understanding.md to match the latest codebase."
Action: Check git status -> read existing docs/project-understanding.md -> preserve
        ## Manual Notes (Preserved on Refresh) and custom sections -> update generated sections
        and Commit Hash -> validate Pass/Fail gate.
```

**Historical snapshot**
```text
Input:  "Create a new investigation snapshot without overwriting the existing doc."
Action: Write docs/project-understanding-YYYY-MM-DD.md (or -2 / -HHMM if same date exists)
        with current metadata and validated diagrams.
```

## Limitations

- Guide-only skill: does not execute application code or run full test suites unless explicitly requested; unexecuted commands must carry `(unverified)`.
- Scope is limited to Markdown project-understanding documentation under `docs/`; excludes CI SVG/PNG rendering pipelines, PlantUML/D2/image generation, planning docs, changelogs, and decision logs.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `references/project-understanding-template.md` is missing or unreadable | Template file absent or inaccessible in skill directory | Use the fallback Investigation Metadata table + 12 headings (`Summary`, `Quick Start For New Contributors`, `Technology Stack`, `Repository Structure`, `Architecture & Diagrams`, `Main Workflows`, `Key Files And Symbols`, `Configuration And Operations`, `Testing Strategy`, `Risks, Gaps, And Open Questions`, `Suggested Reading Order`, `Manual Notes (Preserved on Refresh)`) |
| Huge repository or monorepo slows exploration | Scanning all directories hits token/time limits | Rely on `git ls-files` and structural search to map top-level layout, enforce exclusion paths, cap `docs/` reads to index/`README` + 3–5 docs, and scope to the target package and top 3–5 core flows |
| Zero-documentation legacy codebase | No `README*` or design notes exist to explain domain intent | Derive structure from entry points, manifests, routes, and tests; mark unconfirmed intent with `[Inference]` and list gaps in `Risks, Gaps, And Open Questions` |
| Mermaid diagram exceeds 15 nodes or 2 `subgraph` levels | Too many fine-grained files/functions placed in one diagram | Group nodes by layer/domain, move detailed prose outside the diagram, or split flow detail into the conditional `sequenceDiagram` slot |
