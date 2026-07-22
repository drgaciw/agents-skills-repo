---
name: mfe-strangler-routing
description: >-
  Route-by-route strangler cutover of a legacy SPA to federated remotes: wrapping the
  legacy app behind the shell, flag-controlled route switching, deep-link and session
  preservation, rollback design, and legacy retirement. Use when planning or executing
  any frontend cutover increment. Triggers: strangler routing, route cutover, legacy SPA
  wrap, feature flag routing, frontend rollback.
---

# MFE Strangler Routing

The frontend strangler: put the shell in front of 100% of traffic first, then move route
subtrees from the wrapped legacy SPA to remotes one increment at a time, every cutover a
flag flip with the legacy route warm behind it.

## Increment zero: wrap the legacy

Before any feature moves, the shell fronts everything and the legacy SPA becomes the
catch-all:

- Shell owns the domain's URL space; the legacy app is served as the wildcard route.
  Wrapping options, by legacy malleability: (a) legacy build loaded as a federated/lazy
  module (needs the legacy on compatible tooling — Native Federation has wrappers for
  this); (b) same-origin iframe with a thin bridge (URL sync, auth, height) when (a) is
  intractable — unfashionable but reliable, and it is scaffolding, not architecture;
  (c) edge-level path routing (nginx/gateway serves legacy vs. shell per path) as the
  outermost fallback.
- **URLs must not change for users at increment zero** — same paths, same deep links,
  same bookmarks. The wrap is invisible or it's wrong.
- Auth/session unify here: one token/session shared by shell and legacy (the shell owns
  it; the legacy consumes it via the bridge/interceptor shim). Solve this at increment
  zero — every later increment inherits it.

## Per-increment cutover

1. Remote's routes registered in the shell router **behind a flag**, default OFF; the
   same paths route to the legacy wrap when OFF.
2. **Deep-link parity is a contract:** every legacy URL in the increment's subtree —
   including query params and fragment behavior — resolves identically in the remote.
   Where legacy URLs were ugly, keep serving them as redirects; pinned URL behavior beats
   URL aesthetics until retirement.
3. **Session/state continuity across the seam:** a user mid-journey when the flag flips
   (or who navigates legacy → remote within one session) must not lose work. Rules:
   flags evaluate per-session (sticky), not per-navigation; in-flight draft state either
   lives server-side, or the increment scope includes the whole journey segment so no
   journey crosses the old/new seam mid-flow.
4. **Ramp:** dark deploy → internal users → percentage ramp (session-sticky cohorts) →
   100%, with parity monitoring (error rates, journey completion, API traffic diffs)
   at each step. Rollback triggers defined numerically in advance.
5. **Rollback = flag OFF.** It must remain safe for the whole rollback window: the legacy
   route stays deployed, its data contracts unchanged (coordinate with `backend-sync` —
   an API switch inside the increment extends the rollback analysis to the backend flag
   too; this is why API switches are separate steps).
6. **Retirement:** after the window closes — remove the subtree from the legacy router,
   delete the dead legacy code (own increment, per roadmap), update the wrap's wildcard,
   and record the legacy bundle shrinking (a metric worth charting: it's the program's
   burn-down).

## Navigation during the hybrid years

Cross-seam links: legacy links into migrated routes must hard-navigate to shell routes
(shim the legacy router's navigate for moved subtrees — a lookup table maintained per
increment); remote links into not-yet-migrated routes navigate to the legacy wrap the
same way. The lookup table is generated from the roadmap's increment status — never
hand-maintained in two places.

## Anti-patterns

- Moving a route subtree whose journeys extend beyond it (mid-journey seam crossing) —
  scope increments by journey, not by folder.
- Per-navigation (non-sticky) flag evaluation — users bouncing between old and new UI
  within one session.
- "While we're here" URL redesign during migration — parity first; redesign after
  retirement.
- Letting the wrap acquire features (bridge code growing business logic) — the wrap is
  scaffolding with a demolition date.
- Multiple increments half-ramped at once beyond the agreed in-flight limit (2–3) —
  finish before starting.
