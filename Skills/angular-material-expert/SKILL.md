---
name: angular-material-expert
description: Implement or review Angular Material and CDK behavior, theming, forms, overlays and accessible table interactions.
---

# Angular Material Expert

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Start with the repository's wrapper components and design tokens. Use supported component APIs rather than private MDC selectors. Where the design calls for a link, use a real link; keep checkboxes, menus and other controls independently operable. Restore focus on overlay close. Tie errors to the relevant control and announce asynchronous changes without moving focus.

**Verify:** Use the available component harnesses and a real keyboard flow. Check tab order, Enter/Space, Escape, accessible names for repeated actions, busy/error/empty states and the active theme. Prove a menu click doesn't also navigate.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Follow the shared-ui Material Cosmos contract. Preserve clickable()/rowClick unless migration is requested. Record links are opt-in: Enter/Space on an enabled clickable row fires once; nested links, checkboxes, menus and disabled rows never emit rowClick. Never double-navigate. For a record table, test link navigation, row-menu naming and bulk selection separately; a menu click must not open the record. Do not change quote lifecycle semantics to patch a visual defect.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
