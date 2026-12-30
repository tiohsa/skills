---
name: prototype-coding
description: Use when building rapid prototypes, UI mocks, tech spikes, or walking-skeleton slices. Do not use for full production implementation or refactoring.
metadata:
  author: "skills-maintainers"
  tags:
    - prototyping
    - coding
    - ui-mock
    - tech-spike
---

# Prototype Coding

## Purpose

Build minimal working prototypes tied directly to a verification hypothesis by routing into one of four purpose-built modes: UI/UX verification, technical spike, business flow validation, or evolutionary base (walking skeleton). Intentionally omit production-scale completeness, extensibility, and optimization. Respond in the same language as the user's input unless the user explicitly specifies another language.

## Prerequisites

- A short description of the idea, screen flow, business process, or technical question to validate.
- Optional: read access to an existing repository when building a walking skeleton or reusing existing components.

## Instructions

### Guardrails

1. **Declare explicit exclusions up front**: Before coding, list the items intentionally omitted (for example: authentication, DB persistence, exhaustive error handling, responsive layouts).
2. **Enforce file write boundaries**: Output code in chat only unless the user explicitly asks to create or edit workspace files. Before overwriting an existing file or making destructive changes, request explicit confirmation.
3. **Stay within scope and protect agent config directories**: Restrict file access and command execution to the target workspace. Never read or reference agent-internal configuration directories.
4. **Reuse existing assets first**: Prefer standard libraries, existing UI components, and project templates over writing infrastructure from scratch.
5. **Never auto-install dependencies**: Do not install missing packages or CLI tools automatically. Fall back to standard libraries or propose the install command and wait for user confirmation.
6. **Protect sensitive data**: Never hardcode API keys, credentials, or real personal data in source code or dummy datasets. Redact any exposed secret or credential in logs and output with `<REDACTED>`.
7. **Confirm destructive or external-impact actions**: Require explicit user confirmation before writing to production or external systems, deleting data, or running billable high-volume operations.
8. **Cap retries at 3 attempts**: Stop after at most 3 attempts to resolve an error or try an alternative approach, then report the root cause and blocker clearly.

### Workflow

#### Step 1: Pre-Implementation Gate (Max 3 Questions)

Verify these three items from the user's prompt before writing code:
1. **Lifespan**: Throwaway or evolutionary (walking skeleton)?
2. **Verification hypothesis**: One-line condition defining what proves the prototype succeeded.
3. **Target mode**: Which of the four modes in Step 2 applies.

- If critical details are missing, ask **at most 3 focused questions** before coding.
- If the user asks to proceed with sensible defaults or omits non-blocking details, default to **throwaway** scope with the closest matching mode, state your assumptions in one line, and proceed to Step 2.

#### Step 2: Select Mode and Load Reference

Choose **one** mode matching the primary objective and read **only** its linked reference file:

| Mode | Use Case | Reference |
| :--- | :--- | :--- |
| **UI/UX Verification** | Screen transitions, interaction feel, layout review, stakeholder demos | [references/ui-mock.md](references/ui-mock.md) |
| **Technical Spike** | API integration, library behavior, feasibility, or constraint checks | [references/tech-spike.md](references/tech-spike.md) |
| **Business Flow Validation** | End-to-end walkthrough of a core operational workflow | [references/flow-validation.md](references/flow-validation.md) |
| **Evolutionary Base** | Minimal walking-skeleton vertical slice to validate uncertain product direction | [references/evolutionary.md](references/evolutionary.md) |

- If the request spans multiple modes (for example, a throwaway UI mock combined with production DB schema design), propose splitting the request into separate steps and confirm which single mode to execute first.

#### Step 3: Implement Minimal Prototype and Mark Boundaries

- Follow the selected mode's `Implementation Rules` and enforce its `Explicitly Excluded` list.
- Mark mocked logic and open spec questions using the **target language's comment syntax**:
  - `MOCK: <intent or production replacement plan>` (for example: `// MOCK:`, `# MOCK:`, `<!-- MOCK: ... -->`, `-- MOCK:`)
  - `TODO(spec): <open question or owner>` (for example: `// TODO(spec):`, `# TODO(spec):`, `<!-- TODO(spec): ... -->`, `-- TODO(spec):`)
- Omit polish, generalization, or settings screens that do not directly test the verification hypothesis.

#### Step 4: Pre-Report Self-Check

Run this check before responding and fix any violation:
- Confirm all `Exit Criteria` in the selected mode reference are satisfied.
- Confirm no item listed under `Explicitly Excluded` crept into the implementation.
- Confirm no secrets, PII, or host-specific local absolute paths appear in code or output.

#### Step 5: Deliver Completion Report

Output the result using this template (include the two Technical Spike lines only when running Technical Spike mode):

```markdown
### Prototype Completion Report
- **Applied Mode**: <UI/UX Verification / Technical Spike / Business Flow Validation / Evolutionary Base>
- **Verification Hypothesis**: <One-line definition>
- **Feasibility Verdict (Technical Spike only)**: <Feasible / Conditional / Infeasible>
- **Evidence & Constraints (Technical Spike only)**: <Commands run, observed output/metrics, discovered limits>
- **Run / Preview Instructions**: <Command, file path, or local URL>
- **Verification Steps**:
  1. <Step 1>
  2. <Step 2>
- **Intentionally Omitted Items & Mock Boundaries**:
  - <Omitted item 1>
  - <Mock marker location and replacement plan for production>
```

## Examples

**Input**:
"Create a throwaway single-file HTML prototype so our sales team can review the interaction flow of a new purchase-order approval screen."

**Expected Output Excerpt**:

```markdown
### Prototype Completion Report
- **Applied Mode**: UI/UX Verification
- **Verification Hypothesis**: Sales reviewers can judge whether the list-to-approval flow covers the required fields and actions.
- **Run / Preview Instructions**: Open `prototype/order-approval.html` in a browser.
- **Verification Steps**:
  1. Click an order row in the table to open the detail modal.
  2. Click "Approve" and confirm the status updates to "Approved".
- **Intentionally Omitted Items & Mock Boundaries**:
  - Authentication, authorization, backend API, and DB persistence (all omitted).
  - Order records use a static JSON array (`// MOCK: replace with GET /api/orders in production`).
```

## Limitations

- Do not use for full production implementation of settled specifications (use `clean-code`), behavior-preserving refactoring (use `refactoring`), or local performance tuning (use `performance-optimizer`).
- Do not combine multiple modes in a single run; split multi-mode requests before executing Step 3.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| Prototype grows bloated with unrequested features | Step 1 gate was skipped before coding | Run Step 1 to lock lifespan, hypothesis, and mode, then declare explicit exclusions before writing code |
| Unnecessary package installations are proposed | Building a full-stack scaffold for a narrow test | Reuse standard HTML/CSS/JS or existing repository dependencies; ask before adding any new package |
| Throwaway mock risks being promoted as production code | Mock boundaries and omitted items were undocumented | Tag every mock with `MOCK:` in the target language's comment syntax and list all omissions in the Step 5 report |
| Multi-mode request creates conflicting constraints | UI mock and production-bound design were mixed | Split the request in Step 2, confirm priority, and run one mode per iteration |
