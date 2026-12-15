---
name: spring-boot-web-expert
description: Design or change Spring MVC or WebFlux endpoints, request validation and HTTP compatibility.
---

# Spring Boot Web Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Determine the active stack and contract before changing annotations. Trace request binding, validation, authorization, domain operation and response mapping. Preserve documented error codes, pagination and compatibility. Specify idempotency and version preconditions for writes; distinguish missing input, denied access, conflict and unavailable dependencies. Avoid blocking work on a reactive event loop.

**Verify:** Assert wire-level status, body and headers for success and failure, including stale updates and repeated submissions. Verify rejected operations have no durable side effect.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

For approval submissions preserve the quote version, Idempotency-Key and identical prepared payload on retry. Check server rejection of stale versions and pending-approval deletion before mutation. Do not silently retry a non-idempotent write.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
