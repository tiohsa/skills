# Root Cause Analysis (RCA)

Structured methods for uncovering systemic root causes and designing durable recurrence-prevention controls.

## Table of Contents

- [5 Whys](#5-whys)
- [Fishbone Diagram (4M)](#fishbone-diagram-4m)
- [Iceberg Model](#iceberg-model)
- [Recurrence Prevention Hierarchy](#recurrence-prevention-hierarchy)

---

## 5 Whys

Drill down along a single causal chain by asking "why?" iteratively until reaching an actionable systemic cause.

### Procedure
1. Define the observed failure clearly (impact and confirmed facts).
2. Ask "why did this happen?" and record the evidence-backed immediate cause.
3. Repeat "why?" on the previous cause, up to **5–7 iterations**.
4. Stop as soon as you hit an actionable systemic/process root cause—or when observable evidence runs out.

### Key Principles & Stop Rule
- **Blameless**: Replace "person X made a mistake" with "the system/process allowed that mistake without preventive controls."
- **Fact-based**: Connect every link with verified evidence (logs, code, config, timeline), not guesses.
- **Actionable**: Land on a cause your team can change through design, automation, or controls.
- **Evidence-Exhaustion Stop Rule**: If the next "why?" cannot be supported by confirmed facts, **stop immediately**. Mark the frontier as unverified and list the exact logs, metrics, or artifacts needed to continue—never fabricate causal links.

### Example: Deployment Failure
1. **Why?** The production build failed.
2. **Why?** Dependency versions mismatched between environments.
3. **Why?** `package-lock.json` was not committed to the repository.
4. **Why?** A `.gitignore` rule excluded lockfiles.
5. **Why?** The starter template was adopted without review or a CI lockfile check. (Systemic root cause.)

**Countermeasure**: Fix the template and add a CI gate verifying lockfile presence (Prevent tier).

---

## Fishbone Diagram (4M)

Structure brainstorming across multiple causal dimensions when an incident involves interacting factors.

### Categories (4M)
- **Machine** (systems & infra): Servers, networks, runtime config, CI/CD, observability tools.
- **Material** (data & inputs): Payloads, datasets, schemas, environment variables, lockfiles.
- **Method** (process & design): Algorithms, workflows, deployment procedures, review checklists.
- **Man** (people & coordination): Skill gaps, handoffs, ambiguous ownership, alert fatigue (framed without blame).

### Procedure
1. Place the observed failure at the head of the diagram.
2. Draw main branches for each 4M category.
3. Attach evidence-backed candidate factors under each branch (tag unverified ones separately).
4. Select the top confirmed branch(es) and drill deeper using **5 Whys**.

### Example: Checkout Timeout Incident
```markdown
- **Machine** *(confirmed)*: DB connection pool saturated at 100% during peak traffic.
- **Material** *(unverified)*: Whether payload size spiked for account `<REDACTED>`.
- **Method** *(confirmed)*: Payment call ran inside an open DB transaction without a timeout.
- **Man** *(confirmed)*: No automated review gate flagged external I/O inside DB transactions.
-> Next: Apply 5 Whys to the primary confirmed branch (**Method**).
```

---

## Iceberg Model

Inspect recurring or systemic failures across three layers of depth:

1. **Events** (*What happened?*): Isolated outage, crash, or failed job.
   - *Typical response*: Reactive recovery (restart, hotfix, rollback).
2. **Patterns** (*What trends repeat?*): Fails every month-end, affects peak traffic, repeats after refactors.
   - *Typical response*: Forecasting and detection (monitoring, capacity scaling, rate limits).
3. **Structures** (*What system design produces those patterns?*): Architecture coupling, missing CI gates, unclear ownership, incentive misalignment.
   - *Typical response*: Fundamental redesign and durable engineering guardrails.

Effective postmortem RCA aims to reach the **Structures** layer rather than stopping at **Events**.

### Example: Recurring Month-End Report Failures
```markdown
- **Events**: Month-end billing export job crashed with OOM on 2026-11-30.
- **Patterns**: Same export job timed out or OOM'd at 3 of the last 4 month-ends as row volume grew.
- **Structures**: Batch architecture materializes full result sets in memory and lacks scale CI checks or capacity alerts.
```

---

## Recurrence Prevention Hierarchy

Prioritize countermeasures from strongest to weakest effectiveness:

1. **Eliminate**: Remove the failure condition or automate away the error-prone step entirely.
2. **Prevent**: Insert guardrails that stop the defect before impact (type systems, linters, schema validation, automated tests, CI gates).
3. **Detect**: Surface failures rapidly when they occur (metrics, alerts, redacted structured logging).
4. **Mitigate**: Shrink blast radius and speed recovery (timeouts, retries, circuit breakers, feature flags, rollbacks).
5. **Procedural**: Runbooks, reminders, or manual checklists (lowest reliability; pair with higher tiers whenever feasible).

### What Counts as a Permanent Fix?

"Be more careful" and "double-check next time" are **not** permanent fixes. Durable countermeasures change the system so the same error is **eliminated, prevented, or automatically caught** before causing harm.
