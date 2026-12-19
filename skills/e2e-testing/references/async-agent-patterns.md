# Async, Event-Driven & AI Agent E2E Patterns

## Table of Contents
1. [Async & AI Agent Scope & Boundaries](#1-async--ai-agent-scope--boundaries)
2. [Async Convergence & Bounded Polling (`pollUntil`)](#2-async-convergence--bounded-polling-polluntil)
3. [AI Agent Pyramid, Trace Verification & Hybrid Evaluation](#3-ai-agent-pyramid-trace-verification--hybrid-evaluation)
4. [Safety, Sandboxing & Failure Artifacts](#4-safety-sandboxing--failure-artifacts)

---

## 1. Async & AI Agent Scope & Boundaries

Async workflows (queues, events, webhooks, background workers) and AI agents (LLMs with tool calling, RAG, multi-turn chat) share **delayed eventual convergence**; AI agents add **probabilistic non-determinism** (phrasing variance, hallucination, multi-turn drift).

- **Control boundary:** Event/queue/webhook triggers, user prompts, multi-turn conversation history, context/knowledge base, and available tool definitions.
- **Verification targets:** Final converged state (DB, storage, notifications, external side effects), execution traces (tool names, arguments, invocation counts), structured output / policy compliance, and cost/latency/step ceilings.
- **Test in Async / AI Agent E2E:**
  - Full pipeline convergence (API/event trigger -> worker -> DB persistence / webhook delivery / terminal status)
  - Retry recovery, dead-letter queue (DLQ) routing after exhausted retries, and at-least-once idempotency
  - Agent action/tool trajectory plus real side effects
  - Safety and adversarial resilience (prompt injection, jailbreak, PII leakage, unauthorized/destructive action refusal)
- **Delegate to lower layers:**
  - Individual tool logic, prompt template string formatting, and retry math (unit tests)
  - Exhaustive mocked-LLM tool-routing matrices (integration layer)

---

## 2. Async Convergence & Bounded Polling (`pollUntil`)

1. Trigger the inbound event or job with a unique per-test `correlationId` / `traceId` (or dedicated test topic) so parallel tests never cross-read shared queues or webhook sinks.
2. Wait deterministically for the observable terminal state (`completed` / `failed`, DB record, webhook receipt, or DLQ entry) using bounded polling instead of fixed `sleep(5000)`.
3. Verify at-least-once idempotency (re-delivering the same event/webhook ID yields a single side effect) and confirm exhausted transient failures route cleanly to the DLQ.

```typescript
export async function pollUntil<T>(
  fn: () => Promise<T>,
  predicate: (value: T) => boolean,
  options: { timeoutMs?: number; intervalMs?: number; label?: string } = {},
): Promise<T> {
  const { timeoutMs = 10_000, intervalMs = 200, label = 'condition' } = options;
  const deadline = Date.now() + timeoutMs;
  let lastValue: T | undefined;

  while (Date.now() < deadline) {
    lastValue = await fn();
    if (predicate(lastValue)) return lastValue;
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  throw new Error(`Timed out after ${timeoutMs}ms waiting for ${label}; last value: ${JSON.stringify(lastValue)}`);
}
```

---

## 3. AI Agent Pyramid, Trace Verification & Hybrid Evaluation

Control non-determinism with a **3-tier pyramid**:
1. **Unit tier:** Individual tools, memory, and knowledge-base retrieval logic.
2. **Integration / structured tier:** Mocked or recorded deterministic LLM responses validating tool wiring, multi-agent handoffs, and multi-turn branch paths.
3. **Slim E2E acceptance tier:** A small set of high-value live-LLM end-to-end user journeys.

- **Assert traces and side effects (glass-box), not exact natural-language text:** Verify expected tool calls and arguments, absence of forbidden actions, step/token ceilings, and real persisted DB/API side effects (reusable across multilingual inputs).
- **Hybrid evaluation & CI separation:** Gate PR CI strictly on deterministic checks (JSON schema, required/forbidden tools, step/token budgets, mocked/recorded LLMs). Isolate probabilistic real-LLM evals (rubrics / LLM-as-a-Judge, multi-run pass-rate thresholds) and multi-turn context/correction suites into tagged nightly or pre-release suites. Re-run regressions on prompt, knowledge-base, tool, or LLM model updates.

```typescript
// Glass-box agent assertion: verify tool trajectory, real side effect, and budgets
expect(trace.toolCalls).toContainEqual(
  expect.objectContaining({ name: 'create_booking', args: expect.objectContaining({ city: 'Tokyo' }) }),
);
expect(trace.toolCalls.some((c) => c.name === 'delete_account')).toBe(false);
expect(trace.steps).toBeLessThanOrEqual(8);
const booking = await fetchBookingByCorrelationId(apiClient, correlationId);
expect(booking.status).toBe('confirmed');
```

---

## 4. Safety, Sandboxing & Failure Artifacts

- **Sandbox autonomous actions:** Run agents capable of code execution, shell commands, file mutations, or payments inside isolated sandboxes (MicroVM/container) with stubbed external boundaries and redacted secrets.
- **Adversarial resilience (OWASP LLM Top 10):** Include pre-release tests for prompt injection, jailbreaks (roleplay/encoding), PII leakage, and unauthorized/policy-violating tool calls.
- **Retain rich failure artifacts:** On failure, persist full tool inputs/outputs, LLM prompts/responses, OpenTelemetry spans, and queue/DLQ logs so root causes (auth failure, tool error, prompt drift, data mismatch) can be triaged immediately.
