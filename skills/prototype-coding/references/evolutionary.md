# Evolutionary Base Mode (Walking Skeleton / Minimal Vertical Slice)

Build a minimal, production-capable vertical slice ("walking skeleton") to validate uncertain product direction or architectural fit before investing in full implementation. Unlike full production delivery of settled specs (`clean-code`), restrict scope strictly to the thinnest slice needed to validate the direction without throwaway shortcuts at core boundaries.

## Implementation Rules

1. **Implement only the confirmed thin slice**: Build the smallest end-to-end core needed to test direction; defer speculative features and premature generalization.
2. **Draw minimal replaceable boundaries**: Separate UI, domain logic, and external I/O (DB/API) behind narrow interfaces so internals can evolve without discarding the slice.
3. **Follow existing repository conventions**: Match the target repo's language version, framework patterns, typing rules, and linter/formatter settings.
4. **Add minimal automated checks**: Include focused unit or smoke tests covering the slice's happy path and primary failure path to catch regressions during iteration.
5. **Mark open specifications explicitly**: Tag provisional decisions using the target language's comment syntax with `TODO(spec): <open question and owner>` (for example: `// TODO(spec):`, `# TODO(spec):`, `<!-- TODO(spec): ... -->`).

## Explicitly Excluded (Do Not Build)

- Unsettled adjacent features or speculative future roadmap items
- Early optimization or complex distributed infrastructure
- Single-use abstraction layers with no real variation

## Mode-Specific Guardrails

- Obtain explicit user confirmation before destructive edits to existing files, destructive DB migrations, or deleting existing tests.
- Inject environment-specific configuration via environment variables or existing config files rather than hardcoding paths or endpoints.

## Exit Criteria

- The project builds and the newly added minimal automated tests pass.
- Clean boundaries are in place so subsequent iterations can extend the slice without rewriting or discarding it.
