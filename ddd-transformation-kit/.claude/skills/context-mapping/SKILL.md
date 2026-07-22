---
name: context-mapping
description: >-
  Identify bounded contexts in a legacy codebase and draw the context map using DDD
  relationship patterns (Partnership, Shared Kernel, Customer–Supplier, Conformist, ACL,
  Open Host Service, Published Language, Separate Ways). Use during strategic DDD when
  proposing context boundaries or documenting inter-context relationships. Triggers:
  bounded context, context map, upstream downstream, shared kernel, conformist.
---

# Context Mapping

A bounded context is a boundary within which a model and its language are consistent. The
context map documents how contexts relate — and, critically for a transformation, how the
*teams and code* relate today versus in the target state.

## Identifying boundaries in legacy code

Boundaries earn belief when multiple independent signals agree:

1. **Linguistic:** the same term modeled differently in different places (`Account` as
   login credential vs. ledger entity), or different terms for the same concept. Divergent
   meaning = boundary between; consistent meaning = same context.
2. **Structural:** package cliques with high internal, low external coupling (from the
   dependency graph); separate persistence units; separate Spring contexts or WARs.
3. **Transactional:** clusters of entities written together in transactions belong on the
   same side; boundaries that cut a transactional cluster carry a documented consistency
   cost.
4. **Business capability:** the org's capability map / team ownership. A boundary no team
   can own is unstable (Conway).
5. **Change coupling:** files that always change in the same commits (`git log` co-change
   analysis) resist separation.

Rate each proposed boundary: signals for, signals against, confidence (firm / judgment
call / speculative).

## Relationship patterns

For each edge on the map, pick the pattern that describes the *planned* relationship, and
note the *current* de-facto one (in a legacy monolith, everything starts as an implicit
Shared Kernel — that is the disease being cured):

| Pattern | Meaning | Use in this transformation |
|---|---|---|
| Partnership | two contexts succeed or fail together; coordinated planning | rare; only for genuinely co-evolving core contexts |
| Shared Kernel | shared model/code, jointly owned | avoid for new services; acceptable only for contract artifacts |
| Customer–Supplier | downstream's needs feed upstream's backlog | new service consuming another new service |
| Conformist | downstream adopts upstream's model as-is | acceptable for generic/commodity upstreams; never for core domains |
| Anticorruption Layer | downstream translates upstream's model at the boundary | **default for every edge touching Legacy Core** |
| Open Host Service | upstream offers a public protocol for all consumers | each extracted service's API |
| Published Language | shared, well-documented interchange language | the event catalog + OpenAPI contracts |
| Separate Ways | no integration; duplicate rather than couple | small overlaps where integration costs more than duplication |

## Output format

`context-map.md` containing: PlantUML component diagram (contexts as components, edges
labeled `pattern: current → target`, U/D marking upstream/downstream), a relationship table
(edge, current pattern, target pattern, integration mechanism, migration note), and the
Legacy Core shown as a first-class context whose edges shrink over the roadmap.

```plantuml
@startuml
component "Ordering (core)" as ORD
component "Billing (supporting)" as BIL
component "Legacy Core" as LEG #LightGray
ORD -down-> BIL : Customer–Supplier\n(events, published language)
ORD -right-> LEG : ACL\n(current: shared kernel)
@enduml
```

## Pitfalls

- Contexts ≠ modules ≠ services 1:1. A context may deploy as several services; several
  generic contexts may share one. Map meaning first, deployment later.
- Don't let the entity-relationship diagram drive the map — shared tables indicate today's
  coupling, not tomorrow's boundaries.
- An edge without a named pattern is an undecided edge; leave it visibly undecided rather
  than defaulting silently.
