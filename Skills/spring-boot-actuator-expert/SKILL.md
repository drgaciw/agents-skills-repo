---
name: spring-boot-actuator-expert
description: Configure or review Spring Boot health, readiness, metrics, tracing and management endpoint exposure.
---

# Spring Boot Actuator Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Identify management port, exposure allowlist, authorization and probe consumers. Keep liveness local; readiness should reflect dependencies required to serve traffic, not every optional integration. Bound probe latency. Prefer existing observations and low-cardinality dimensions. Never use user IDs, raw paths, exception bodies, tokens or request payloads as metric tags.

**Verify:** Check anonymous versus authorized responses, startup and recovery, dependency loss and probe timeout. Confirm no details leak and metric cardinality remains bounded.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Distinguish an intentionally disabled AI capability from a failed dependency. A missing optional model must not force an unrelated service into a restart loop. Keep quote IDs, tenant data, prompts and provider keys out of telemetry.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
