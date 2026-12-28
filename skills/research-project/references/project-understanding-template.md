# [Project Name] Project Understanding

| Field | Value |
|---|---|
| Investigation Date | `YYYY-MM-DD` |
| Target Root | `[relative path or repository root]` |
| Commit Hash | `[git rev-parse --short HEAD or N/A]` |
| Target Scope | `[full repository or monorepo package/app]` |

> Remove this guidance block and all placeholders (`TODO`, `TBD`, bracketed text, blank rows/bullets) before finalizing; keep intentional `[Inference]` tags, and use `Unconfirmed`, `N/A`, or `Needs Verification` where needed. Anchor claims with `path` + symbol name (optional `:line`), mark unexecuted commands `(unverified)`, list environment variable key names only (no secret values), and link to accurate `README.md` / `AGENTS.md` sections instead of duplicating them.

## Table of Contents

- [Summary](#summary)
- [Quick Start For New Contributors](#quick-start-for-new-contributors)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Architecture & Diagrams](#architecture--diagrams)
- [Main Workflows](#main-workflows)
- [Key Files And Symbols](#key-files-and-symbols)
- [Configuration And Operations](#configuration-and-operations)
- [Testing Strategy](#testing-strategy)
- [Risks, Gaps, And Open Questions](#risks-gaps-and-open-questions)
- [Suggested Reading Order](#suggested-reading-order)
- [Manual Notes (Preserved on Refresh)](#manual-notes-preserved-on-refresh)

## Summary

- Purpose:
- Primary users or use cases:
- Current confidence:

## Quick Start For New Contributors

- Reference docs: (link to `README.md` or `AGENTS.md` if setup/commands are already documented accurately)
- Read first:
- Run locally:
- Run tests:
- Useful commands:

## Technology Stack

| Area | Technology | Evidence (`path` + symbol) |
|---|---|---|
| Runtime |  |  |
| Frameworks |  |  |
| Package/build |  |  |
| Test tools |  |  |
| Storage/integrations |  |  |

## Repository Structure

| Path | Role |
|---|---|
| `path/` |  |

## Architecture & Diagrams

<!-- Remove before finalizing: Describe the main modules, boundaries, and dependency direction. Keep at most 3 Mermaid diagrams total, each with <= 15 nodes and <= 2 subgraph levels; quote flowchart node labels and stateDiagram-v2 descriptions containing Japanese, spaces, or special characters (do not quote sequenceDiagram participants/messages); avoid style/classDef; use -.-> with [Inference] for unverified edges; mask real hostnames/IPs/secrets/internal vault resource names with abstract labels. -->

### System & Module Architecture (Required)

```mermaid
flowchart TD
  User["User / Caller"] --> Entry["Entry Point"]
  Entry --> Core["Core Module"]
  Core --> Storage["Primary DB"]
```

**Evidence:**
- `path/to/entry` (`entrySymbol`)
- `path/to/core` (`coreSymbol`)

### Primary Request / Data Flow (Conditional)

<!-- Remove before finalizing: Include when a primary flow crosses multiple layers from entry (HTTP/CLI/Event) to persistence or external integrations; otherwise remove this subsection. Add an optional 3rd diagram (stateDiagram-v2 or flowchart) only when async jobs, state transitions, or environment boundaries are critical. -->

```mermaid
sequenceDiagram
  participant Caller as Caller
  participant Entry as Entry Handler
  participant Core as Core Service
  Caller->>Entry: Request / Command
  Entry->>Core: Invoke
```

**Evidence:**
- `path/to/handler` (`handlerSymbol`)
- `path/to/service` (`serviceSymbol`)

## Main Workflows

### [Workflow Name]

- Entry point (`path` + symbol):
- Key files (`path` + symbol):
- Flow:
- Validation or tests:

## Key Files And Symbols

| File + Symbol | Why it matters |
|---|---|
| `path/to/file` (`SymbolName`) |  |

## Configuration And Operations

- Environment variables (key names only from `.env.example` or code references):
- Config files:
- Build/deploy notes:
- Logging/observability:

## Testing Strategy

- Test locations:
- What is well covered:
- Gaps or unknowns:
- Recommended validation commands (append `(unverified)` if not executed):

## Risks, Gaps, And Open Questions

| Item | Evidence or `[Inference]` | Follow-up |
|---|---|---|
|  |  |  |

## Suggested Reading Order

1. `README.md`
2. `path/to/entrypoint` (`EntrySymbol`)
3. `path/to/core/module` (`CoreSymbol`)

## Manual Notes (Preserved on Refresh)

<!-- Human-written notes in this section are preserved when refreshing docs/project-understanding.md. -->
