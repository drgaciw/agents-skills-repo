# Angular MFE Transformation Kit — Legacy Angular → DDD-Aligned Micro-Frontends

A Claude Code agent and skill suite for decomposing a legacy Angular (v12+) monolith SPA
into domain-aligned micro-frontends, mirroring the backend's DDD microservice decomposition
1:1. Target architecture: **Nx monorepo + Native/Module Federation** — a thin shell
application composing federated remotes at runtime, each remote owned by a bounded context,
each shipped as its own container in a frontend container layer separate from the backend
service containers.

This kit is the frontend sibling of the **DDD Transformation Kit** (backend). It consumes
the backend program's artifacts (`docs/ddd/02-strategic/`, `04-carving/`) as its alignment
contract and reuses its governance model (phase gates, decision log, evidence standards).

## Installation

```bash
cp -r angular-mfe-transformation-kit/.claude /path/to/legacy-frontend-repo/
cp angular-mfe-transformation-kit/CLAUDE.md.example /path/to/legacy-frontend-repo/CLAUDE.md
```

If frontend and backend live in one repo, merge the two kits' `.claude/` directories —
names are disjoint by design (`fe-` prefix on all frontend agents).

## Architecture of the suite

```
                     ┌────────────────────────────────┐
                     │  fe-mfe-orchestrator (opus)     │  phase-gated, syncs with backend program
                     └───────────────┬────────────────┘
      ┌──────────────┬──────────────┼───────────────┬──────────────────┐
  Phase F1       Phase F2        Phase F3        Phase F4           Phase F5
  DISCOVER       ALIGN           DESIGN          PLATFORM           MIGRATE+VERIFY
      │              │               │               │                  │
 fe-legacy-     fe-context-     fe-boundary-    fe-platform-      fe-migration-
 archaeologist  aligner         architect       engineer          engineer
                                                                  fe-verification-
                                                                  gatekeeper
```

### Agents (`.claude/agents/`)

| Agent | Phase | Model | Access | Purpose |
|---|---|---|---|---|
| `fe-mfe-orchestrator` | all | opus | full | Runs the frontend program; enforces gates; keeps frontend increments in lockstep with backend extraction increments |
| `fe-legacy-archaeologist` | F1 | sonnet | read-only | SPA inventory: routes, modules, components, state, API-call surface, shared/coupled code, styling debt |
| `fe-context-aligner` | F2 | opus | read-only | Maps UI routes/journeys onto the backend bounded contexts; flags UI that spans contexts; produces the frontend context map |
| `fe-boundary-architect` | F3 | opus | read-only | Designs the remotes: one per context, shell contract, shared-surface minimization, cross-MFE communication rules, extraction roadmap |
| `fe-platform-engineer` | F4 | sonnet | read/write | Builds the Nx workspace, shell, federation config, design-system lib, CI per-remote container pipeline — the platform increments land on |
| `fe-migration-engineer` | F5 | sonnet | read/write | Migrates legacy features into their remotes per increment; wires strangler routing in the shell |
| `fe-verification-gatekeeper` | all gates | sonnet | read + test-exec | Visual/E2E characterization of legacy journeys, parity proof per increment, boundary fitness functions |

### Skills (`.claude/skills/`)

| Skill | Used by | Purpose |
|---|---|---|
| `ui-journey-storming` | archaeologist, aligner | Recover user journeys, screen flows, and UI-side domain events from routes, guards, and components |
| `frontend-context-alignment` | aligner, orchestrator | Method for mapping UI to backend bounded contexts; handling cross-context screens; composition patterns |
| `module-federation-architecture` | boundary architect, platform engineer | Shell/remote design with Native Federation: contracts, versioning, shared dependencies, runtime composition |
| `nx-boundary-enforcement` | platform engineer, gatekeeper | Nx workspace layout, tags and `enforce-module-boundaries`, affected-graph CI |
| `design-system-extraction` | platform engineer, migration engineer | Harvest shared UI into a versioned design-system lib without creating a new coupling hub |
| `mfe-strangler-routing` | orchestrator, migration engineer | Route-by-route strangler cutover in the shell: flags, fallbacks, rollback |
| `frontend-characterization-testing` | verification gatekeeper | Pin legacy UI behavior: E2E journey pins, visual regression, API-contract recording |
| `mfe-container-delivery` | platform engineer | Containerized delivery of shell + remotes on a separate frontend layer: nginx images, manifest-driven composition, cache/versioning, CSP |

## The phase-gated workflow

1. **F1 DISCOVER** — `fe-legacy-archaeologist` → `docs/fe-ddd/01-inventory/` (route map,
   module/dependency graph, state inventory, API-call matrix, shared-code hotspots).
2. **F2 ALIGN** — `fe-context-aligner` → `docs/fe-ddd/02-alignment/` (route→context matrix,
   cross-context screen register, frontend context map). **Gate FG1:** human sign-off on
   the alignment — jointly with backend G1 if both programs run together.
3. **F3 DESIGN** — `fe-boundary-architect` → `docs/fe-ddd/03-design/` (remote catalog,
   shell contract, shared-dependency policy, communication rules, extraction roadmap).
   **Gate FG2:** human sign-off on remote boundaries and roadmap.
4. **F4 PLATFORM** — `fe-platform-engineer` builds the Nx workspace, shell, design system,
   and container pipeline; walking-skeleton remote proves the pipeline end to end.
   **Gate FG3:** walking skeleton deployed and green.
5. **F5 MIGRATE & VERIFY** — per increment: gatekeeper pins journeys → migration engineer
   moves the feature into its remote → shell routes cut over behind a flag → gatekeeper
   proves parity. **Gate FG4 (repeating):** parity green before the next increment.

## Backend synchronization

The frontend program does not invent domain boundaries — it inherits them:

- `fe-context-aligner` treats the backend `bounded-contexts.md` and `context-map.md` as
  upstream truth; disagreements (UI evidence suggesting different boundaries) are escalated
  to the joint decision log, not resolved unilaterally.
- Frontend extraction increments reference their backend counterparts. Default order:
  a remote cuts over to its context's new microservice API when that backend increment
  reaches G3-green; until then the remote talks to the legacy API through the same
  contract the backend team published.
- Container separation: frontend images (shell + remotes, static assets behind nginx)
  deploy on their own layer/namespace, scale and release independently of backend services,
  and reach the backend only through the published gateway.

## Conventions

Same governance as the backend kit: artifacts under `docs/fe-ddd/<phase>/`, append-only
with `-rN` revisions; evidence citations (file:line) mandatory; ADR-style
`docs/fe-ddd/decision-log.md`; program state in `docs/fe-ddd/program-status.md`;
read-only frontmatter for analysis agents.
