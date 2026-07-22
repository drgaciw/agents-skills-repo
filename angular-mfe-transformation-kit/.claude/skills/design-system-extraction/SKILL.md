---
name: design-system-extraction
description: >-
  Harvest shared UI from a legacy Angular codebase into a versioned design-system library
  without recreating a coupling hub: token extraction, component candidacy rules, API
  hardening, migration of consumers, and governance. Use when building or growing the
  shared design-system lib during MFE decomposition. Triggers: design system, shared UI,
  component library, design tokens, UI kit extraction.
---

# Design System Extraction

The design system is the one *deliberate* shared surface between remotes. Extracted well,
it keeps the fleet visually coherent with a handful of stable primitives; extracted badly,
it becomes the new monolith — every remote coupled to a fat UI lib that must release in
lockstep. The discipline is in what you refuse to admit.

## What goes in — the candidacy bar

A component earns entry only if **all** hold:

1. **Domain-free.** It renders what it's told; it knows no context's models, calls no
   API, reads no store. A `CustomerCard` is not a candidate; a `Card` is. (The legacy
   `shared/` folder fails this test constantly — that's why you harvest selectively
   instead of bulk-importing it.)
2. **Multi-context demand, today.** Used (or verifiably about to be) by 2+ contexts —
   from the F1 `shared-surface.md` fan-in evidence, not speculation. Single-context
   components stay in that context's `ui` lib until demand is real.
3. **Stable semantics.** Its meaning won't change per context. If Ordering and Billing
   both want a "status chip" but argue about its states, it's two components (or a
   token-driven primitive), not one shared one.

Everything else: tokens first, primitives second, patterns (compositions like form
layouts, empty states) third, and full page templates almost never.

## Extraction order

1. **Tokens before components:** colors, type scale, spacing, elevation, motion, breakpoints
   — mined from the legacy global styles (expect to find 40 grays; the consolidation to a
   token set is a design decision, record it). Ship as CSS custom properties provided by
   the shell, consumed by all remotes; components read tokens, never literals.
2. **Primitives by fan-in ranking:** harvest from the highest-fan-in legacy shared
   components, **rewriting to the bar** (standalone, signals-based inputs, a11y complete,
   token-driven, zero domain knowledge) rather than copying. The legacy component's API
   is evidence of need, not a spec.
3. **Consumers migrate per increment:** the migration engineer swaps legacy shared UI for
   design-system primitives as features move to remotes — the legacy `shared/` folder
   drains rather than transplants, and dies with the legacy app.

## API hardening

Shared components are public APIs versioned forever; design them like it: typed inputs
with sane defaults, content projection over configuration flags (slots beat 30 booleans),
emit semantic events (`(confirmed)`) not DOM minutiae, a11y built in (focus, ARIA,
keyboard) so remotes can't ship it broken, visual states (loading/error/empty/disabled)
complete on day one — retrofitting states across a fleet is the expensive path.

## Versioning and governance

- Semver, published as a buildable lib with a changelog; breaking changes = major +
  migration notes + a fleet upgrade window (tie to the shared-dependency skew policy).
- Storybook (or equivalent) is the contract documentation; a component without stories
  and a11y notes isn't released.
- Visual regression tests per component per theme — the design system is where visual
  parity of the whole fleet concentrates.
- One steward (person or rotating role) owns admission decisions against the candidacy
  bar; admission requests and rejections go in the decision log. Fitness function: alert
  when the design system's project count or its dependents' coupling grows abnormally
  (the hub reforming), and when any domain type appears in its imports (hard fail).

## Anti-patterns

Bulk-importing legacy `shared/`; a `SmartTable` that fetches data (domain leak);
per-context forks of shared components (fix the token/theming layer instead); the design
system depending on platform libs (auth, flags) — it renders, it doesn't decide.
