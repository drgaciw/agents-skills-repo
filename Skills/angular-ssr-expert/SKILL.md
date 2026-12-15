---
name: angular-ssr-expert
description: Plan server rendering, prerendering and hydration for Angular routes with explicit cache and identity boundaries.
---

# Angular SSR Expert

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Classify routes by SEO need, build-time data availability, personalization and freshness. Isolate browser-only APIs until client rendering; preserve server/client markup parity. Bound server-side fetches, keep state request-scoped and transfer only safe, necessary fields. Do not cache authenticated HTML or its embedded data across tenants. Check redirect and error status at the server boundary.

**Verify:** Compare initial HTML, hydrated UI and direct navigation. Test two identities against the same URL, a failed fetch, and a browser-only widget. Report whether the real SSR target was built and served or only unit-tested.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Check for an existing server target in the selected Nx app. If none exists and this is an ordinary authenticated CRM/CPQ screen change, skip SSR and explain why. Do not enable a new rendering or caching mode for a client-only defect.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
