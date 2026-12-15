---
name: angular-signals-expert
description: Design signal-based Angular component state, derived values, inputs and interop with existing Observables.
---

# Angular Signals Expert

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Separate writable source state from computed projections. Keep computed functions pure and avoid effect-driven state copying. Use effects only at side-effect boundaries with cleanup; do not construct subscriptions on repeated reads. Keep cancellation, backpressure and ordered asynchronous writes in streams. Create one conversion at the ownership boundary, defining the initial value and error path.

**Verify:** Change each dependency independently; assert visible updates without unrelated recomputation. Check destroy/recreate and failed async reads. Confirm required APIs exist in the installed Angular release.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

In Quote Detail and the CRM wizard, separate local signal transitions from server persistence. Restore by record ID and version; a resumed URL is not proof of a durable record. Use angular-rxjs-expert for request ordering; do not introduce NgRx as a side effect.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
