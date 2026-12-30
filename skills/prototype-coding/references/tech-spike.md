# Technical Spike Mode (Throwaway)

Prove the technical feasibility of a specific integration, library behavior, data transformation, or constraint in minimal time. Discard the spike code after capturing findings.

## Implementation Rules

1. **Do not build a UI**: Implement a CLI script, a minimal isolated test, or a single-file runnable snippet.
2. **Hit the core directly**: Skip surrounding plumbing and invoke the target API, library, or algorithm directly.
3. **Probe 1 to 2 boundary conditions**: Verify the happy path and measure at least one relevant constraint (for example: timeout, rate limit, large payload, or malformed response).
4. **Capture reproducible evidence**: Print or report the exact commands run, stdout/stderr excerpts, measured values, and discovered limits.

## Explicitly Excluded (Do Not Build)

- Screen UI, styling, or layout adjustments
- Production abstractions, layered architectures, or shared frameworks
- Retry infrastructure, monitoring logs, or operational error recovery
- Adjacent features unrelated to the core technical question

## Mode-Specific Guardrails

- Load API keys and credentials from environment variables only; never embed them in spike scripts.
- Run non-destructive read/test operations by default; obtain explicit user confirmation before mutating external resources or running billable batch calls.

## Exit Criteria

- State a clear verdict: `Feasible`, `Conditional`, or `Infeasible`.
- Provide reproducible commands, observed results/metrics, and constraints backing that verdict.
