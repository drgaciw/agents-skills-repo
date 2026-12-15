---
name: angular-type-safety-expert
description: Make Angular, TypeScript and template contracts precise at API, form, routing and component boundaries.
---

# Angular Type Safety Expert

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Inspect inherited tsconfig and template checking settings. Treat network, storage and route inputs as unknown until validated. Use discriminated unions for exclusive states and exhaustive handling for transitions; distinguish absent, null, empty and zero. Align typed forms and disabled-field serialization with the API. Prefer narrowing over casts, assertions or disabling strictness.

**Verify:** Type-check the affected build target and templates. Add invalid-payload and missing-field cases plus a valid round trip. Avoid introducing a validation dependency when an existing parser suffices.

Consult references/validation-tools-comparison.md only when choosing a validation approach.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Match shared-models and shared-data-access to the public wire shape, including quote version, optional approval fields and exact money representation. Never convert a missing price to zero or assert a fresh version from client state.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
