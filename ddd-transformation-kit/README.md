# DDD Transformation Kit — Legacy Java/Spring → Microservices

A Claude Code agent and skill suite for decomposing a legacy Java/Spring monolith into
Spring Boot 3.x microservices using Domain-Driven Design, executed as a full-lifecycle,
evidence-driven transformation program.

## Installation

Copy the `.claude/` directory into the root of your legacy repository:

```bash
cp -r ddd-transformation-kit/.claude /path/to/legacy-repo/
cp ddd-transformation-kit/CLAUDE.md.example /path/to/legacy-repo/CLAUDE.md   # merge if one exists
```

Claude Code discovers agents in `.claude/agents/` and skills in `.claude/skills/`
automatically. Verify with `/agents` and `/skills` (or ask "list available agents").

## Architecture of the suite

```
                        ┌─────────────────────────────┐
                        │   ddd-orchestrator (opus)    │   phase-gated program manager
                        └──────────────┬──────────────┘
        ┌───────────────┬─────────────┼──────────────┬────────────────┐
   Phase 1          Phase 2       Phase 3         Phase 4          Phase 5
   DISCOVER         STRATEGIC     TACTICAL        CARVE            MIGRATE+VERIFY
        │               │             │               │                │
 legacy-          strategic-     tactical-      service-        spring-boot-
 archaeologist    domain-        ddd-designer   boundary-       migration-engineer
                  modeler                       architect       data-decomposition-
                                                                specialist
                                                                acl-builder
                                                                verification-
                                                                gatekeeper
```

### Agents (`.claude/agents/`)

| Agent | Phase | Model | Access | Purpose |
|---|---|---|---|---|
| `ddd-orchestrator` | all | opus | full | Runs the phase-gated program; delegates to all subagents; owns the transformation backlog and decision log |
| `legacy-archaeologist` | 1 | sonnet | read-only | Codebase inventory: modules, packages, entities, transactions, dependencies, hotspots, complexity |
| `strategic-domain-modeler` | 2 | opus | read-only | Bounded contexts, context map, ubiquitous language glossary, core/supporting/generic classification |
| `tactical-ddd-designer` | 3 | opus | read-only | Aggregates, entities, value objects, domain events, repositories, invariants per context |
| `service-boundary-architect` | 4 | opus | read-only | Service carving plan, API contracts, data ownership, extraction sequencing (strangler fig roadmap) |
| `data-decomposition-specialist` | 4–5 | sonnet | read/write | Database-per-service decomposition, shared-table breakup, sync strategies, migration scripts |
| `spring-boot-migration-engineer` | 5 | sonnet | read/write | Scaffolds Spring Boot 3.x services, migrates code, wires Spring Cloud infrastructure |
| `acl-builder` | 5 | sonnet | read/write | Anti-corruption layers, façades, and translation adapters between new services and the legacy core |
| `verification-gatekeeper` | all gates | sonnet | read + test-exec | Characterization tests, parity verification, fitness functions; approves/blocks phase gates |

### Skills (`.claude/skills/`)

| Skill | Used by | Purpose |
|---|---|---|
| `event-storming-from-code` | archaeologist, strategic modeler | Reverse event storming: recover domain events, commands, and policies from legacy code |
| `context-mapping` | strategic modeler, orchestrator | Identify bounded contexts and draw the context map with DDD relationship patterns |
| `aggregate-design` | tactical designer | Aggregate boundary rules, invariant analysis, right-sizing heuristics |
| `strangler-fig-migration` | boundary architect, orchestrator | Incremental extraction sequencing, routing/interception, rollback strategy |
| `characterization-testing` | verification gatekeeper | Pin legacy behavior with golden-master and approval tests before touching code |
| `database-decomposition` | data specialist | Patterns for splitting a shared database: views, sync, outbox, CDC, cutover |
| `anti-corruption-layer` | acl-builder | ACL design: translators, façades, published language, conformist trade-offs |
| `spring-boot-3-service-scaffold` | migration engineer | Opinionated Spring Boot 3.x/Java 21 service template with hexagonal layout and Spring Cloud wiring |

## The phase-gated workflow

Run the whole program by asking the orchestrator, e.g.:

> Use the ddd-orchestrator agent to begin the DDD decomposition of this codebase.

Or run phases individually:

1. **Discover** — `legacy-archaeologist` produces `docs/ddd/01-inventory/` (module map,
   dependency graph, entity catalog, transaction inventory, hotspot report).
2. **Strategic design** — `strategic-domain-modeler` produces `docs/ddd/02-strategic/`
   (bounded context candidates, context map, glossary, core-domain chart).
   **Gate G1:** human review of context boundaries — the single most expensive thing to get wrong.
3. **Tactical design** — `tactical-ddd-designer` produces `docs/ddd/03-tactical/`
   (per-context aggregate models, domain events, invariants).
4. **Carve** — `service-boundary-architect` + `data-decomposition-specialist` produce
   `docs/ddd/04-carving/` (extraction roadmap, API contracts, data ownership matrix).
   **Gate G2:** human approval of the extraction sequence and contracts.
5. **Migrate & verify** — per extraction increment: `verification-gatekeeper` pins behavior →
   `spring-boot-migration-engineer` scaffolds and migrates → `acl-builder` isolates the legacy
   seam → `verification-gatekeeper` proves parity. **Gate G3 (repeating):** parity report green
   before the next increment starts.

All agents write their outputs as markdown/PlantUML/JSON under `docs/ddd/` so every artifact
is diff-able and reviewable in a PR.

## Conventions

- Artifacts live in `docs/ddd/<phase>/`; agents never overwrite a prior phase's artifacts,
  they append revisions (`-r2`, `-r3`).
- Every recommendation must cite evidence: file paths, class names, line references, metrics.
- The orchestrator maintains `docs/ddd/decision-log.md` (ADR-style) and `docs/ddd/backlog.md`.
- Read-only analysis agents are restricted to non-mutating tools by their frontmatter so a
  discovery pass can never modify the legacy code.

## Complementary account skills

If you also have these skills installed at the account level, the agents will benefit from
them and reference the same vocabulary: `ddd-refactoring` (tactical refactoring recipes),
`spring-framework-strategy` (Spring 6/Boot 3 migration detail), `spring-advisor`
(starter/dependency selection), `cyclomatic-complexity-java` (hotspot metrics).
