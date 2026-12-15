---
name: angular-architect
description: Choose Angular feature boundaries, route structure, state ownership and integration seams; not a framework migration by default.
---

# Angular Architect

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Trace one real journey from route and guard through state to data access. Name the owner of each write, cache and durable identifier. Prefer a feature boundary to a new shared layer. Contrast the smallest compatible change with the next credible option; justify federation or global state with a concrete deployment or ownership constraint. Preserve the workspace's current module/standalone mix, DI scopes and lazy boundaries unless a migration is in scope.

**Verify:** Map deep links, reload, authorization, teardown and a failed API round trip to tests. Check imports for cycles and cross-feature leakage; record one reversible rollout step.

Use references/architecture-decision-records.md for a requested ADR, references/design-patterns.md for tradeoffs and references/project-scaffolding.md only for a new project.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Use frontend/libs/cpq/quotes and frontend/libs/cpq/approvals for feature ownership. Keep reusable primitives in shared-ui; do not put deal or quote policy in shared components. Check AGENT.md: signals + HttpClient are the baseline, NgRx requires accepted steering. Route control behavior to angular-material-expert and cancellation to angular-rxjs-expert.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
