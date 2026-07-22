---
name: aggregate-design
description: >-
  Design aggregates for tactical DDD: boundary heuristics, invariant analysis, right-sizing,
  reference-by-id rules, and decomposing legacy JPA object graphs and god-entities into
  aggregates. Use when defining aggregate roots, entities, and value objects for a bounded
  context, or when deciding what must be transactionally consistent. Triggers: aggregate,
  aggregate root, invariant, value object, entity boundary, god entity.
---

# Aggregate Design

An aggregate is a consistency boundary: the set of objects that must be transactionally
consistent to enforce a business invariant, modified through one root, loaded and saved as
a unit. It is not a data-loading convenience and not an object graph.

## The design procedure

1. **List the true invariants** for the concept: rules that must never be observed broken,
   even for a millisecond, by any transaction. In legacy code, find them in validation
   logic, `@Transactional` write-clusters, DB constraints, and the bug tracker/git history
   ("fix: totals out of sync"). Write each as a sentence: *"An order's line totals must
   equal its header total at commit."*
2. **Distinguish invariants from eventual expectations.** "Inventory should reflect
   shipments" is usually eventual (an event flow), not transactional. Misclassifying
   expectations as invariants is the #1 cause of bloated aggregates.
3. **Draw the smallest boundary enforcing each true invariant.** Default = one entity.
   Add members only when a listed invariant needs them in the same transaction.
4. **Everything else is referenced by identity** (`CustomerId`, not `Customer`), with
   cross-aggregate consistency via domain events.
5. **Stress-test the boundary:** concurrency (two users editing the same aggregate — is
   contention acceptable? version/lock strategy?), size (can it grow unbounded — an
   `Account` holding all its `Transactions` cannot be an aggregate), and lifecycle (members
   must be created/deleted with the root).

## Decomposing legacy god-entities

A legacy `Customer` with 80 fields and 15 `@OneToMany`s is several aggregates plus value
objects wearing one class. Split by: invariant clusters (fields validated together),
write-pattern clusters (fields updated by the same use cases), and context ownership (the
strategic map may split it across contexts entirely). Fields that change together live
together; fields that merely display together belong to read models.

## Value objects

Anything defined by its attributes rather than an identity: `Money` (never `BigDecimal
amount` + `String currency` loose), `Address`, `DateRange`, `Quantity`, ids as typed
wrappers (`OrderId`). Immutable, self-validating in the constructor, equality by value.
Legacy primitive-obsession fields are the harvest list: any field pair that travels
together, any `String` with a format check, any `BigDecimal` with a currency nearby.

## Legacy JPA mapping cautions

- Legacy `@OneToMany(fetch = EAGER)` graphs are not evidence of aggregate boundaries —
  they're evidence someone fought lazy-loading exceptions and lost.
- Bidirectional mappings across your intended boundary must become unidirectional +
  id reference; note each as a migration task.
- `CascadeType.ALL` across the boundary is a bug in the target model; cascade is an
  intra-aggregate concept.

## Output format (per aggregate)

```markdown
### Aggregate: Order
Root: Order | Members: OrderLine | VOs: Money, Quantity, OrderId, CustomerId
Invariants:
  - I1: sum(line.total) == order.total (evidence: OrderServiceImpl.recalc():312, DB CHECK)
  - I2: no line may be added after status >= SHIPPED (evidence: OrderValidator:88)
References out: CustomerId, ProductId (by id only)
Emits: OrderPlaced, OrderShipped
Concurrency: optimistic @Version; contention low (single-user edit pattern)
Maps from: com.acme.order.OrderBean, OrderHelper, parts of CustomerBean (shipping pref fields)
Consistency compromises: stock reservation moves to eventual via OrderPlaced → decision-log #14
```

Rules of thumb: most aggregates are one entity plus value objects; a justification citing
performance belongs in a read model; a justification citing "they're always used together"
is not an invariant; if two aggregates always change in the same transaction, the boundary
is wrong — merge them or find the missing event.
