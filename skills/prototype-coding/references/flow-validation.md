# Business Flow Validation Mode (Throwaway / Semi-Evolutionary)

Validate end-to-end whether a core business workflow (for example: input -> review -> process -> output) works smoothly and matches real operational procedures.

## Implementation Rules

1. **Focus on the core path plus 1 to 2 frequent exceptions**: Implement one complete happy path and only 1 to 2 realistic edge cases (such as input variation or send-back/rejection).
2. **Use realistic dummy data**: Match realistic field names, digit counts, and volume feel so domain reviewers can spot gaps immediately.
3. **Use minimal pseudo-persistence**: When state must survive reloads, use `localStorage`, a local JSON file, or lightweight SQLite, and tag the boundary with `MOCK: <production replacement plan>` in the target language's comment syntax (for example: `// MOCK:`, `# MOCK:`, `-- MOCK:`).
4. **Keep structure flat and easy to tweak**: Avoid heavy abstraction so stakeholder feedback can be applied rapidly between review rounds.

## Explicitly Excluded (Do Not Build)

- Full role-based access control (RBAC) or audit logging
- High-load scaling, full concurrency control, or locking guarantees
- Monitoring, alerting, backup, or operational tooling
- Admin consoles or master-data maintenance screens outside the validated flow

## Mode-Specific Guardrails

- Anonymize all dummy data; do not use real customer data or confidential operational records.
- Do not connect to or mutate production databases or live external systems without explicit approval.

## Exit Criteria

- Domain reviewers can execute the end-to-end workflow and pinpoint missing fields, unnecessary steps, or mismatches with real operations.
- Mock persistence boundaries and handoff constraints for productionization are documented in the completion report.
