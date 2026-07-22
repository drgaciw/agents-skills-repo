---
name: frontend-characterization-testing
description: >-
  Pin the current behavior of a legacy SPA before migration and prove parity after:
  E2E journey pins, visual regression snapshots, API-traffic recording, deep-link and
  history contracts, and determinism control in browser tests. Use before any frontend
  migration increment and for every FG4 parity run. Triggers: frontend characterization,
  journey pin, visual regression, E2E parity, HAR recording, UI golden master.
---

# Frontend Characterization Testing

Pin what the legacy UI *does* — journeys, pixels, traffic, URLs — then diff the remote
against the pins. Same doctrine as backend characterization: the code is the spec, quirks
are pinned not fixed, and parity is a like-for-like diff at the seam being cut (here: the
route/journey level, since that is where the strangler cuts).

## The four pin layers (per increment)

1. **Journey pins (primary).** Playwright (or the org's E2E tool) scripts per pinned
   journey: navigation sequence, form interactions, assertions on *semantic* outcomes
   (URL reached, success state visible, list updated, validation message shown —
   verbatim, typos included). Cover per journey: happy path, each validation/error path,
   browser back at every step, refresh mid-journey, direct deep-link entry to each
   interior URL.
2. **Visual pins.** Screenshot snapshots at the agreed viewport matrix (desktop/tablet/
   mobile breakpoints × the supported themes) at each journey step's stable point.
   Component-level snapshots are worthless for parity across a rewrite (DOM changes);
   *page-level* renders are the contract users see. Set diff thresholds consciously:
   anti-aliasing tolerance yes, layout shift no.
3. **API traffic pins.** Record request/response traffic per journey (Playwright
   route interception → HAR-like fixtures): endpoints called, order-insensitive payload
   semantics, headers that matter (auth, locale). Double duty: (a) parity diff — the
   remote must emit equivalent traffic; (b) the recordings become the mock fixtures the
   migration engineer develops against.
4. **Contract pins.** URL contracts (every route + meaningful query-param combination →
   what renders), title/breadcrumb per route, `localStorage`/`sessionStorage` keys the
   increment reads/writes, and a11y baseline (axe scan results per journey step — pinned
   as the floor, not aspirationally improved during migration).

## Determinism control

Browser tests rot without discipline: freeze the clock (`page.clock` / injected `Clock`);
seed or stub randomness; stub all *out-of-scope* network (third parties, analytics) —
in-scope API calls hit the real legacy backend for pinning, replay fixtures for the
remote's development loop, and the real backend again for the parity run; fix locale and
timezone explicitly per run (and pin at least one non-default locale — legacy
locale bugs must survive migration); mask genuinely volatile UI (timestamps, generated
ids) via stable test-id selectors and snapshot masks, sparingly.

## Parity protocol (FG4)

1. Freeze and tag the pin suite; the identical suite runs against both paths.
2. Legacy path (flag OFF): must be green — proves pins still hold before crediting the new path.
3. Remote path (flag ON): full run; diff per pin layer.
4. Every deviation is a failure unless cross-referenced to an approved decision-log entry
   (e.g., a scheduled API switch changes traffic pins — expected and documented).
   Visual diffs within threshold pass; over threshold require human review with the
   before/after pair in the report.
5. Report `parity-<increment>.md`: per-pin verdicts, artifacts (traces, screenshots,
   HAR diffs) linked, GO/NO-GO.

## Conventions

Suites in `e2e/characterization/<increment>/` named `pin_<journey>_<variant>.spec.ts`;
fixtures and snapshots beside them, versioned; a manifest per increment mapping pinned
behaviors ↔ specs so the pin report is generatable; CI runs pins headless with retries
**zero** — a flaky pin is a broken pin, fix the determinism, don't retry it green.
