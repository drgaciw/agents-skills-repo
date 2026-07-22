---
name: nx-boundary-enforcement
description: >-
  Nx monorepo layout and mechanical boundary enforcement for DDD-aligned micro-frontends:
  workspace structure, tag scheme, enforce-module-boundaries rules, library types, and
  affected-graph CI. Use when creating or policing the Nx workspace structure, defining
  library boundaries, or configuring per-remote CI. Triggers: nx workspace, module
  boundaries, nx tags, affected graph, library structure, monorepo boundaries.
---

# Nx Boundary Enforcement

The Nx workspace makes context boundaries *mechanical*: tag every project with its scope
(context) and type, then let `@nx/enforce-module-boundaries` fail the build on violations.
Architecture that isn't lint-enforced is architecture by hope.

## Workspace layout

```
apps/
  shell/                       # the shell application
  <context>/                   # one app per remote (thin: bootstrap + federation config)
  <context>-e2e/
libs/
  <context>/feature-<name>/    # routed/smart features of that context
  <context>/ui/                # presentational components private to the context
  <context>/data-access/       # API clients, state for the context
  <context>/domain/            # models, validation — the context's frontend domain
  shared/design-system/        # the ONLY shared UI
  shared/util-<name>/          # pure cross-cutting utilities (few)
  platform/auth|flags|events/  # shell-contract client libs
```

Remote apps stay thin; features live in libs so the dependency graph (and therefore the
boundary rules and affected-detection) can see everything.

## Tag scheme

Two dimensions per project in `project.json`:

- `scope:<context>` (e.g., `scope:ordering`), plus `scope:shared`, `scope:platform`,
  `scope:shell`
- `type:app | type:feature | type:ui | type:data-access | type:domain | type:util`

## The rules (eslint `@nx/enforce-module-boundaries`)

```jsonc
"depConstraints": [
  // scope isolation: a context depends only on itself + shared + platform
  { "sourceTag": "scope:ordering",
    "onlyDependOnLibsWithTags": ["scope:ordering", "scope:shared", "scope:platform"] },
  // ...one block per context (generate them; keep them uniform)...
  // shared depends only on shared
  { "sourceTag": "scope:shared", "onlyDependOnLibsWithTags": ["scope:shared"] },
  // platform depends on shared + platform
  { "sourceTag": "scope:platform",
    "onlyDependOnLibsWithTags": ["scope:platform", "scope:shared"] },
  // shell composes but owns no domain: platform + shared only (remotes load at runtime)
  { "sourceTag": "scope:shell",
    "onlyDependOnLibsWithTags": ["scope:platform", "scope:shared"] },
  // type layering within a context
  { "sourceTag": "type:feature",
    "onlyDependOnLibsWithTags": ["type:feature", "type:ui", "type:data-access", "type:domain", "type:util"] },
  { "sourceTag": "type:ui", "onlyDependOnLibsWithTags": ["type:ui", "type:domain", "type:util"] },
  { "sourceTag": "type:data-access", "onlyDependOnLibsWithTags": ["type:data-access", "type:domain", "type:util"] },
  { "sourceTag": "type:domain", "onlyDependOnLibsWithTags": ["type:domain", "type:util"] },
  { "sourceTag": "type:util", "onlyDependOnLibsWithTags": ["type:util"] }
]
```

Note what the scope rules encode: **no context depends on another context** — cross-context
composition is runtime federation via the shell, invisible to the static graph, which is
exactly why the static rule can be absolute.

## Enforcement discipline

- Rules active from the first commit of the workspace; CI treats violations as errors.
- **No `eslint-disable` for boundary rules, ever.** A needed exception is a design change:
  orchestrator sign-off + decision-log entry + rule change, so the rulebook stays the
  single source of truth.
- Watch the shared creep: alert (fitness function) when `scope:shared` gains projects or
  when any shared lib's fan-in includes every context — that's the coupling hub reforming.
- `nx graph` snapshots belong in phase artifacts; the verification gatekeeper diffs the
  graph per increment against the remote catalog.

## Affected-graph CI

Per PR: `nx affected -t lint,test,build,e2e` — only touched projects and dependents run.
Per merge to main: affected remotes build images and deploy (see `mfe-container-delivery`);
untouched remotes ship nothing. This is the payoff of thin apps + everything-in-libs: the
blast radius of a change is computed, not assumed. Cache aggressively (Nx cache/remote
cache); a full-fleet rebuild should be the rare worst case, not the norm.
