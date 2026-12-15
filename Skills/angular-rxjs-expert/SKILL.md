---
name: angular-rxjs-expert
description: Choose RxJS stream lifetimes, cancellation and ordering for Angular requests, events and effects.
---

# Angular RxJS Expert

Inspect the owning Angular/Nx project, package manifest, lockfile and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Write down what happens when two inputs arrive before the first response. Use switchMap for replaceable reads, concatMap for ordered work, exhaustMap to ignore duplicates while busy, or bounded mergeMap when independent calls can overlap. Unsubscribing cannot undo a server write. Scope errors to the request if the input stream must survive. Define cache reset and destruction explicitly; prefer the template's subscription lifecycle.

**Verify:** Exercise slow-first/fast-second responses, an error followed by success, duplicate input, late subscription and destruction. For writes, verify server idempotency before retry.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

In Quote Detail capture canAutoReprice() before the line mutation. Only an eligible flat quote auto-calculates; ramp or continuation reloads for seller review and manual Calculate. If save succeeds but reprice fails, reload the saved edit, surface stale pricing and retry Calculate only, never the line write. Switch quote IDs mid-request and verify an earlier success or error never replaces the new view. Leave monetary rollup to the server.

From frontend/, identify the owning Nx project in project.json. Run its local Nx test and typecheck targets (e.g. nx run cpq-quotes:test and nx run cpq-quotes:typecheck). Include shared-ui and affected consumers for shared edits. For behavior changes, identify the relevant Playwright flow; report mocked versus live UAT separately.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
