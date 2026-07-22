---
name: module-federation-architecture
description: >-
  Design and implement shell + federated remotes for Angular using Native Federation
  (Module Federation compatible): manifest-driven composition, exposed-surface contracts,
  shared dependency strategy, version skew, error isolation, and federation testing. Use
  when designing the MFE shell, configuring federation, or defining remote contracts.
  Triggers: module federation, native federation, shell remote, federated remote, exposed
  module, shared dependencies, remote manifest.
---

# Module Federation Architecture (Angular)

Runtime composition: a thin shell loads independently built and deployed remotes from a
manifest. For current Angular, prefer **Native Federation** (`@angular-architects/native-
federation`, esbuild-based, import-map semantics); the architecture below applies to
webpack Module Federation identically.

## Topology rules

- **One shell.** It owns: the remote manifest, top-level routing, auth/session, design
  tokens, flags, the event bus, error boundaries. It contains zero business features.
- **One remote per bounded context** (deviations are decision-log entries). A remote
  exposes, at minimum, its route entry (`./routes` → lazy route config). Component
  exposures beyond routes are contract items — each documented and contract-tested.
- **Remotes never know about each other.** No remote imports another's exposed modules;
  cross-remote composition happens in the shell or via the cataloged patterns only.
- **The manifest is deploy-time config**, not build-time: the shell fetches
  `federation.manifest.json` (per environment) at bootstrap; a remote release = publish
  new remote bundle + bump its manifest URL. No shell rebuild to release a remote — if
  releasing a remote requires rebuilding the shell, federation is misconfigured.

## Exposed-surface contract

Per remote, maintain `federation.contract.md`: exposed name, type signature, semantic
contract (inputs/outputs, events emitted, routes claimed, guards expected from shell),
and version. Rules: exposures are append-only within a major; the shell (or consuming
remote, if an approved exposed-component pattern) has a **federation contract test** that
loads each exposure at CI time against the deployed remote and fails on drift — this test
is what makes independent deploys safe.

## Shared dependencies

The `shared` config is the riskiest line in the architecture. Policy:

- `@angular/*`, `rxjs`, the design-system lib: `singleton: true, strictVersion: true` —
  a hard version contract across the fleet. Manage skew by fleet upgrade cadence
  (platform first, remotes within a defined window), not by relaxing strictness —
  `strictVersion: false` with singletons trades a load-time error for runtime undefined
  behavior; choose the loud failure.
- Everything else: default **not shared**. Duplicated lodash costs kilobytes; a shared
  wrong version costs an outage. Add to `shared` only with a measured size justification.
- The design-system lib is versioned semver and is the only shared code that contains
  UI; no domain models in shared libs — cross-context data shapes come from API
  contracts, generated per remote.

## Isolation and failure behavior

- Every remote route in the shell wraps in an error boundary: remote load failure →
  fallback UI + retry + telemetry, never a white screen; a broken remote must not take
  the shell or sibling remotes down.
- Remotes own their internal state and their API layer (including their interceptors);
  the shell injects only what the shell contract promises (auth token accessor, flags,
  event bus, theme). Anything else a remote needs from "outside" is a contract change.
- Styles: remotes ship component-scoped styles only; global CSS belongs to the shell's
  token layer. One global stylesheet per fleet, owned by the design system.

## Testing the federation itself

Three layers: (1) contract tests per exposure (above); (2) a composition smoke — CI
boots the shell against the *deployed* manifest of the target environment and walks one
route per remote; (3) version-skew check — CI compares each remote's shared-dependency
versions against the fleet baseline and fails outside the allowed window.

## Anti-patterns

- Fat shell (features accreting "temporarily") — the shell is a router, not a home.
- Remote-to-remote imports "just this once" — that is the monolith rebuilding itself.
- Sharing state libraries between remotes (a shared NgRx store across remotes recreates
  the global-state monolith with extra steps).
- Exposing many fine-grained components — each is a public API to version forever;
  expose routes, not widget catalogs.
- Treating the manifest as build config — environment-specific manifests belong to
  deploy config so composition can vary without rebuilds.
