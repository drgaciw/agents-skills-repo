---
name: spring-boot-data-expert
description: Work on Spring persistence, repositories, transaction boundaries, schema evolution and concurrency.
---

# Spring Boot Data Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Identify the actual database and migration tool. Trace who owns the write, when the transaction commits, and how retries reconcile partial outcomes. Keep uniqueness and concurrency guarantees enforceable by the store. Inspect joins, query counts and stable pagination. For money, agree on unit versus extended and gross versus net before aggregating; do not subtract an already-applied discount. Keep released migrations immutable.

**Verify:** Use the target engine for constraints, concurrent writes and upgrade tests. Assert persisted state after clearing the session. Distinguish embedded-database coverage from production-engine evidence.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

For flat quote totals, test Calculate: 100 gross, 10 off -> 90 net; clone -> 90; add unrelated 20 -> 110; remove -> 90. Assert both DTO and fresh persistence before any UI reprice. Check quantity > 1 against the pricing contract and preserve stale/approval invalidation. See QuoteServiceCloneTest and QuoteLineItemService.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
