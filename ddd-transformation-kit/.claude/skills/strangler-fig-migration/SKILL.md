---
name: strangler-fig-migration
description: >-
  Plan and execute strangler-fig extraction of microservices from a monolith: interception
  and routing options, increment sequencing heuristics, feature-flag cutover, rollback
  design, and legacy retirement. Use when sequencing extractions, choosing where to
  intercept traffic, or designing reversible cutovers. Triggers: strangler fig, extraction
  sequencing, incremental migration, traffic routing, cutover, rollback plan.
---

# Strangler Fig Migration

Extract functionality incrementally: new growth around the old tree, traffic redirected
seam by seam, legacy code retired only after the replacement has proven itself in
production. Never big-bang.

## Choosing the interception point (per increment)

| Seam | Mechanism | Best when | Cost |
|---|---|---|---|
| Edge/HTTP | gateway (Spring Cloud Gateway) routes path/header/percentage to new service | inbound API/UI traffic, clean URL boundaries | lowest-risk, coarse-grained |
| Legacy façade | existing legacy interface gets a delegating, feature-flagged impl calling the new service | logic invoked deep inside the monolith, no clean URL | touches legacy code; surgical |
| Message | consume the legacy's queue/topic in the new service; or split topics | async workloads, batch replacements | ordering + idempotency work |
| Data/CDC | new service fed by change-data-capture from legacy tables | read models, reporting, shadow-run validation | eventual lag; write path stays legacy |
| Shadow/dark launch | mirror traffic to new service, compare, discard responses | high-risk increments needing production-grade parity proof before cutover | infra effort; side-effect suppression needed |

Prefer the seam closest to the edge that fully covers the increment's scope. Combine:
shadow first, then percentage rollout at the same seam.

## Sequencing heuristics

Order increments by expected information gain and risk containment:

1. **First: the pipeline-prover.** Low coupling, modest value, real traffic — its purpose
   is to prove scaffold, CI/CD, observability, gateway, parity process end to end.
2. **Early: high-churn supporting contexts.** Change-frequency data (hotspots report) tells
   you where extraction pays back fastest in delivery speed.
3. **Middle: core-domain contexts,** once the pipeline is trusted and the published
   language has stabilized through real use.
4. **Late: god-entity battlegrounds and deep-transactional clusters** — after surrounding
   contexts have stabilized their claims on the contested data.
5. **Last: retirement increments** — deleting quarantined legacy code and shared views;
   schedule them explicitly or they never happen.

Each increment declares: scope, seam, entry criteria (contracts approved, behavior pinned),
exit criteria (parity green, flag at 100%, rollback window expired), blast radius, rollback.

## Cutover and rollback discipline

- Every cutover is a **flag flip, not a deploy**. Deploy dark; ramp 0% → 1% → 10% → 50% →
  100% with parity/error monitoring at each step; the legacy path stays warm until the
  rollback window closes.
- Rollback must work *after* writes have occurred on the new path. That means: during the
  ramp, writes either dual-land via the sync mechanism in the data plan, or the increment
  is scoped so the new service owns writes atomically from 0%. State the choice per
  increment; "we'll roll forward" is not a rollback plan.
- Define rollback triggers numerically in advance (error-rate delta, parity mismatch count,
  latency SLO breach) so 2 a.m. decisions are mechanical.

## Anti-patterns

- **The 80% strangler:** extractions stall once the easy contexts are done and the program
  quietly ends with two systems forever. Countermeasure: retirement increments in the
  roadmap with owners, and the Legacy Core's shrinking contract reviewed at every G3.
- **Strangling by layer** (extracting "the service layer" or "the DAO layer") — always
  strangle by business capability, full stack including data.
- **Seam sprawl:** many flags half-ramped simultaneously. Limit concurrent in-flight
  increments (2–3) and finish before starting.
- **Silent scope growth:** an increment that discovers it needs "just one more table" goes
  back through the roadmap, not onward.
