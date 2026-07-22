---
name: spring-boot-3-service-scaffold
description: >-
  Opinionated scaffold for new Spring Boot 3.x / Java 21 microservices extracted from the
  monolith: hexagonal project layout, dependency baseline, contract-first inbound adapters,
  outbox event publication, Spring Cloud wiring, Testcontainers test slices, Dockerfile,
  and observability defaults. Use when creating any new service in the transformation.
  Triggers: scaffold service, new microservice, service template, Spring Boot 3 setup.
---

# Spring Boot 3 Service Scaffold

Every extracted service starts from this shape so the fleet stays uniform. Deviations are
allowed but recorded in the service's README under "Deviations".

## Baseline

Java 21 (use virtual threads for servlet workloads: `spring.threads.virtual.enabled=true`),
Spring Boot 3.x (latest GA line), Maven or Gradle matching the org standard, container
images via Buildpacks (`bootBuildImage`) or a distroless Dockerfile.

Dependency baseline (adjust per service; consult the `spring-advisor` account skill if
present): `web` (or `webflux` only with a documented reason), `validation`, `data-jpa` +
Flyway, `actuator`, Micrometer + OTLP registry + tracing bridge, `spring-cloud-starter-config`,
`resilience4j-spring-boot3`, `springdoc-openapi` (serving the *approved* contract),
Testcontainers + `spring-boot-testcontainers`, MapStruct for adapter mapping, Lombok only
if the org already uses it. Kafka: `spring-kafka` + the org's schema registry client.

## Layout (hexagonal)

```
services/<service>/
  src/main/java/<org>/<context>/
    domain/            # aggregates, VOs, domain events, repository interfaces, domain services
    application/       # use-case services, transaction boundaries, port/in + port/out interfaces
    adapter/in/rest/   # controllers generated/written against the approved OpenAPI + mappers
    adapter/in/messaging/
    adapter/out/persistence/   # JPA entities (SEPARATE from domain model) + repository impls
    adapter/out/messaging/     # outbox relay, event publishers
    adapter/out/legacy/        # ACLs (see anti-corruption-layer skill)
  src/main/resources/  # application.yml (profiles: local, test; env config via config server)
  src/test/java/       # unit (domain, no Spring), slice (@WebMvcTest/@DataJpaTest), IT (Testcontainers)
  db/migration/        # Flyway; V1__init.sql owns the service schema
  README.md            # purpose, owned context, contracts, runbook links, deviations
```

Non-negotiables: domain layer has no Spring/JPA/legacy imports (ArchUnit test included in
the scaffold); JPA entities are adapter-layer classes mapped to/from aggregates (no
`@Entity` on domain classes); controllers contain zero logic beyond mapping + validation.

## Contract-first inbound

The approved OpenAPI in `docs/ddd/04-carving/api-contracts/` is the source of truth:
generate interfaces/DTOs from it (openapi-generator) or hand-write and verify with a
contract test that diffs the served spec against the approved one. The service must fail
its build when it drifts from the approved contract.

## Events out: transactional outbox

Domain events are appended to an `outbox` table in the same transaction as the aggregate
change; a relay (polling or Debezium) publishes to Kafka with the aggregate id as key.
At-least-once + consumer idempotency is the fleet contract — every consumer handles
duplicates (idempotency key or upsert semantics). No `@TransactionalEventListener`-then-
publish without the outbox; that loses events on crash.

## Spring Cloud wiring

Config from config server (label per environment; no secrets in git — use the org vault
integration); gateway route registration documented in the service README and added to the
gateway config repo per the roadmap's seam definition; resilience4j defaults (2 s timeout,
3 retries idempotent-only, circuit breaker) on every outbound HTTP client, tuned per
dependency; health groups: `readiness` includes downstream-critical checks, `liveness`
never does.

## Observability defaults

JSON structured logs with `traceId`/`spanId` and the extraction-increment tag; RED metrics
per endpoint + outbox lag + consumer lag exported; OTLP tracing on inbound, outbound,
messaging, and the ACL seam (the seam span is what makes strangler debugging tractable).

## Definition of done for a scaffold

Builds green including ArchUnit and contract tests; `docker compose up` (or the org's local
stack) starts the service with its datastore and passes readiness; a walking-skeleton
endpoint and one outbox event flow work end to end in the integration test; README complete.
