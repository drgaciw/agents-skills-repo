---
name: spring-boot-security-expert
description: Review or implement Spring authentication, tenant scoping, authorization and security regression tests.
---

# Spring Boot Security Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Map routes to the active filter chain and method policy. Identify authenticated identity, resource owner, tenant, issuer and audience; take permissions from trusted server data, not request claims alone. Default new routes to denied access. Preserve CSRF protection where credentials are browser-sent and use narrowly scoped CORS. Keep credentials and personal data out of examples and diagnostics.

**Verify:** Use synthetic identities for unauthenticated, wrong role, wrong tenant, and allowed cases. Check rejected writes leave state unchanged. Distinguish mock identity tests from real issuer or browser integration.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Use synthetic seller, designated approver and unrelated actor fixtures. Test tenant separation and server-enforced approval tier. A client-supplied role or tier cannot authorize a state change. Keep mock JWT coverage distinct from a real Entra sign-in.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
