---
name: angular-testing-expert
description: Build Angular component, router, service and end-to-end regressions using the workspace's existing test runner.
---

# Angular Testing Expert

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Name the user-observable failure and select the lowest layer that exposes it. Drive inputs, routes and accessible controls rather than internal properties. Use HTTP test utilities to verify request shape, count, cancellation and failures. Use harnesses for Material interactions. Prefer deterministic events and a controlled scheduler to arbitrary sleeps. Keep at least one real integration assertion when persistence, authentication or navigation is the risk.

**Verify:** Demonstrate the regression before and after when feasible. Reopen persisted records with a fresh read, not cached signals. Report commands, pass/fail/skip counts, and mocked dependencies.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

For an edited quote distinguish successful save followed by failed reprice from a rejected bulk write. After a bulk version conflict (409), clear stale selection, reload the latest quote and require a new edit. Do not replay the rejected write or Calculate. For successful saves test the stale gate and price recovery separately. For a saved CRM record capture a real ID and verify fresh navigation and list results. A mocked API or visual snapshot is not browser UAT with authenticated services.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
