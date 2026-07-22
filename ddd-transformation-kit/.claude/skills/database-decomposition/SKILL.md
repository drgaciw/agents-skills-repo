---
name: database-decomposition
description: >-
  Pattern catalog for splitting a monolith's shared relational database into per-service
  datastores: expand/migrate/contract, shared views, dual-write with reconciliation, CDC,
  outbox, severed foreign keys, reference data, and cutover verification. Use when planning
  or executing any database split, shared-table breakup, or data migration for service
  extraction. Triggers: database per service, split schema, shared table, foreign key
  across services, outbox, CDC, dual write, data cutover.
---

# Database Decomposition

The database is where monolith coupling is realest and mistakes are least reversible.
Every split follows one law: **expand → migrate → contract**, with both old and new code
working at every intermediate step.

## Transition patterns (choose per increment)

| Pattern | Mechanism | Use when | Watch out |
|---|---|---|---|
| Shared view phase | new service reads legacy tables via views scoped to its ownership | first step almost always; decouples schema shape before location | views are debt with an end date |
| Database wrapping service | legacy DB access routed through the owning service's API | many writers to a contested table | latency on hot paths |
| Dual-write + reconciliation | writers write both stores; job reconciles and reports drift | short cutover windows needing warm standby data | never trust it without the reconciliation job; time-box it |
| CDC replication | Debezium-style capture feeds the new store/projections | read models, shadow validation, zero-touch-legacy feeds | eventual lag; DDL changes break connectors |
| Transactional outbox | service writes events + state in one tx; relay publishes | the *end state* for all event publication from new services | relay idempotence; ordering per key |
| Backfill + delta + cutover | bulk copy, then deltas (CDC/timestamps), then flip | the actual move of ownership | the delta window and the point of no return |

## Severed relationships

When a foreign key would cross service boundaries:

- **Replace the FK with ownership + id.** The non-owner stores the id (as an opaque value)
  and a projection of the fields it truly needs, maintained by events.
- **Integrity moves from constraint to process:** deletion becomes a domain question
  (can a Customer be deleted with open Orders? — that rule was hiding in the FK). Make the
  rule explicit in the owning service; add an async consistency-check job that reports
  orphans rather than pretending they can't happen.
- **Joins become one of:** API composition (few rows), a read-model projection maintained
  by events (hot paths), or an analytics store fed by CDC (reporting). Legacy cross-context
  reporting queries are the long tail — inventory them early (they hide in BI tools and
  cron'd SQL, not in the codebase).

## Reference data

Small, slow-changing lookup tables (countries, currencies, codes): replicate per service
(seeded, versioned) or embed in the service; do not build a "reference data service" that
becomes a runtime dependency of everything. Ownership of *changes* stays with one steward;
distribution is by published dataset version.

## Verification (non-negotiable per step)

- Row-count and checksum queries per table per step, written before the step runs.
- Reconciliation jobs during any dual-running phase, with drift alerts, not just logs.
- A rehearsal run against a production-sized copy before any cutover touching >1 GB or
  >10 min of migration time; measure the window, don't estimate it.
- The runbook marks the **point of no return** in bold and states the rollback for every
  step before it.

## Anti-patterns

- Integration-by-database "temporarily" left in place with no retirement increment — the
  view phase must have an end date in the roadmap.
- Splitting the schema along table lines instead of aggregate lines — the new service's
  schema serves its aggregates; deliberate denormalization beats mirroring legacy 3NF.
- Two writers to one table as a steady state — every step has exactly one writer per table,
  or a time-boxed dual-write with reconciliation.
- Migrating data and behavior in one increment when they can be separated — move reads
  first (CDC/views), then writes, then delete.
