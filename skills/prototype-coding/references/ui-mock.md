# UI/UX Verification Mode (Throwaway)

Validate screen transitions, information layout, and interaction feel for stakeholder review. Build for speed and discard after specifications stabilize.

## Implementation Rules

1. **Cover one scenario**: Build only the screens needed to walk through the single user scenario defined in the Step 1 gate (start to finish).
2. **Reuse existing assets**: Use plain HTML/CSS/JS, existing UI components, or an already-installed lightweight framework instead of authoring custom styles or infrastructure.
3. **Run completely on mock data**: Avoid backend requests; drive the UI with static JSON or in-memory arrays. Tag each mock using the target language's comment syntax with `MOCK: <intent or replacement plan>` (for example: `// MOCK:`, `<!-- MOCK: ... -->`).
4. **Prioritize skeleton over polish**: Focus on information hierarchy, layout, and clickable transitions rather than visual effects or animations.
5. **Keep startup to one step**: Deliver either a single HTML file that opens directly in a browser or a route served immediately by the existing project's local dev server.

## Explicitly Excluded (Do Not Build)

- Backend APIs and database persistence
- Authentication, authorization, and session management
- Strict input validation and exhaustive error handling
- Unit tests, E2E tests, and performance optimization
- Unrequested responsive breakpoints or settings screens

## Mode-Specific Guardrails

- Use strictly fictional dummy data; exclude real customer records or confidential business information.

## Exit Criteria

- A reviewer can complete the target user scenario solely through UI interactions.
- Every omitted capability and `MOCK:` boundary is listed in the completion report.
