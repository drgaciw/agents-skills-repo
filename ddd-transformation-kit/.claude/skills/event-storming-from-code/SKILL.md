---
name: event-storming-from-code
description: >-
  Reverse event storming: recover domain events, commands, actors, and policies from an
  existing legacy Java/Spring codebase instead of a workshop. Use during discovery and
  strategic DDD when identifying bounded contexts, recovering the ubiquitous language, or
  reconstructing business processes from code. Triggers: event storming, domain events from
  code, recover domain model, reconstruct business process, pivotal events.
---

# Event Storming From Code

Classic event storming uses a workshop with domain experts and orange stickies. On a legacy
transformation you often start from the other end: the code is the only complete record of
the business process. This skill recovers the event-storming artifacts from source.

## Where domain events hide in legacy Java/Spring

Legacy code rarely has explicit events. Recover them from their disguises:

| Disguise | What to look for | Recovered event |
|---|---|---|
| Status transitions | enum/String status fields + the setters/UPDATE statements that change them | one event per meaningful transition (`OrderShipped`, not `StatusChanged`) |
| Audit columns | `created_at`, `approved_by`, `cancelled_date` writes | the past-tense action the column records |
| Direct method chains | `orderService.complete()` calling `inventoryService`, `emailService`… | the event the caller would publish; each callee is a policy/reaction |
| DB flags + batch jobs | polling for `processed = false` rows | the event the flag encodes; the job is a subscriber |
| JMS/Kafka/Spring events | existing `@EventListener`, listeners, topics | events (verify names against actual payload semantics) |
| Triggers & stored procedures | audit/cascade triggers | events at the data layer that the app layer never sees |
| Log statements | "Order 123 shipped" info logs | events considered business-significant enough to log |

## Procedure

1. **Harvest candidates** per package/module using the table above; use Grep for status
   enums, audit-column writes, listener annotations, and `INSERT INTO .*audit` patterns.
   Record: candidate event name (past tense), producing class:line, trigger (command/user
   action/schedule), data written.
2. **Name in business language.** Rename technical candidates (`FlagUpdated`) to what a
   domain expert would say (`InvoiceApproved`). Where you cannot, mark it — an unnameable
   event usually means implementation detail, not domain event.
3. **Recover commands and actors.** For each event, trace backward: which controller/
   endpoint/job/queue triggered it, and which role calls that entry point (from security
   annotations, UI routes, API consumers).
4. **Recover policies.** "Whenever X happens, we do Y": synchronous call chains, listeners,
   triggered jobs. Policies crossing package clusters are context-relationship evidence.
5. **Build the timeline.** Order events into business-process flows (order-to-cash,
   onboarding…). Identify **pivotal events** — points where vocabulary and actors change
   (e.g., `OrderPlaced`: before it, shopping vocabulary; after it, fulfillment vocabulary).
6. **Cluster.** Group events sharing vocabulary, actors, and data between pivotal events.
   Clusters are bounded-context candidates; hand them to context mapping.

## Output format

Produce `event-storm.md` with: the harvest table (event, producer evidence, command, actor,
policies), the timeline(s) as a Mermaid or PlantUML sequence, pivotal events highlighted,
and the resulting cluster list. Every row cites file:line evidence.

## Pitfalls

- CRUD is not a process: `CustomerUpdated` harvested from a generic edit screen is noise
  unless a business rule hangs off it. Prefer events with reactions.
- One legacy method often hides several events (a 400-line `process()` doing approve +
  allocate + notify). Split by the distinct state mutations.
- Absence of an event is also a finding: business-critical transitions with no audit trail
  belong in the risk report.
