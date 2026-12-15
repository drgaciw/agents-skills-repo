---
name: spring-boot-architect
description: Decide Spring Boot module boundaries, dependency management, configuration and transaction ownership.
---

# Spring Boot Architect

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Identify the build's Java toolchain, Boot parent or platform, active profiles and deployment constraints. Trace a use case from adapter to owner of the invariant, storage and outbound effects. Choose the smallest boundary that preserves transactionality; compare process separation only if independently deployable ownership justifies the failure modes. Use typed, validated configuration and avoid logging resolved secrets.

**Verify:** Check startup under test and deployment-like profiles, missing required configuration, module dependencies and rollback behavior. Record the smallest migration and fallback, including data compatibility.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Check backend/pom.xml and the service POM. Keep quote-service, approval-routing and pricing-service authorities separate. Treat synchronous service edges as architecture decisions. Check ADR status and hold flags; do not silently introduce dual reads.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
