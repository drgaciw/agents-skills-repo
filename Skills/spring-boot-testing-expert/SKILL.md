---
name: spring-boot-testing-expert
description: Select and implement unit, Spring slice, integration and end-to-end tests with the module's test stack.
---

# Spring Boot Testing Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Start from a concrete acceptance criterion. Test pure logic without the context; use a focused slice for mapping, validation or adapters; boot the application only for wiring or cross-layer behavior. Use the configured database engine for locking, SQL and migrations. Use an approved container runtime or existing harness, never assume Docker Desktop. Control clocks, fixtures and external services.

**Verify:** Verify each intended test was discovered and actually ran. Include failure, retry or rollback where relevant. Separate compilation, skipped tests, mocked boundaries and live dependencies in results.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

For a quote-only unit run use the repository Maven wrapper from backend/ with -pl services/quote-service -am -Punit-tests test. Check test counts per module; a reactor-wide -Dtest can leave dependencies without matching tests. A selective run is not full verify. For approval-routing, simulate a persisted routing receipt followed by a quote-save failure; repeat the same request and assert a single canonical ID. Test concurrency, stale version rejection and recovery. Add replay tests only when event compatibility is in scope.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
