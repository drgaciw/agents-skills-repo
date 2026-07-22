---
name: anti-corruption-layer
description: >-
  Design and implement anti-corruption layers between new microservices and legacy systems:
  ports-and-adapters ACL structure, translators, strangler façades, semantic mismatch
  handling, resilience at the seam, and ACL retirement. Use whenever new domain models must
  interoperate with legacy code, APIs, or data without model leakage. Triggers:
  anti-corruption layer, ACL, translator, legacy facade, model leakage, legacy integration.
---

# Anti-Corruption Layer

An ACL is a translation boundary that lets a clean model use a messy upstream without
absorbing its concepts. In a strangler migration ACLs point both ways: new services calling
the Legacy Core, and legacy façades delegating to new services.

## Structure (service-side, hexagonal)

```
services/orders/
  domain/                      # zero legacy imports — enforced by ArchUnit
  application/
    port/out/CustomerDirectory.java     # port named in THIS context's language
  adapter/out/legacy/
    LegacyCustomerDirectoryAdapter.java # implements port; calls legacy API/DB/view
    LegacyCustomerTranslator.java       # legacy shape -> domain VOs; all quirks die here
    LegacyCrmClient.java                # transport only (REST/SOAP/JDBC)
```

The port answers a domain question (`CustomerDirectory.creditProfileFor(CustomerId)`), never
mirrors a legacy operation (`getCustDataFullV2`). Design the port from the consuming
context's need; let the adapter suffer the mismatch.

## Translation rules

- Translate **once, at the boundary**; no legacy DTO crosses into application/domain, no
  domain object serialized toward legacy.
- Build a translation map per seam and keep it in the design note:
  `CUST_MST.CR_LMT (NUMBER, -1 = unlimited) → CreditLimit (Money | Unlimited)`.
- **Semantic mismatches are the real work** — enumerate explicitly: magic values (`-1`,
  `"N/A"`, `9999-12-31`), overloaded fields (status column encoding two concepts),
  implicit units/currencies/timezones, fixed-length padding, code-page relics, "same" enums
  with divergent value sets. Every mismatch gets a decision: map, reject, or default —
  and a test.
- Translators are pure and total: any legacy value either maps or produces a typed
  translation error; never let a `null` or magic value tunnel through into the domain.

## Resilience at the seam

The legacy is now a remote dependency with unknown failure modes; every outbound ACL call
gets timeout + retry-with-backoff (idempotent calls only) + circuit breaker (resilience4j),
and a defined degraded behavior per port method (fail the use case, serve stale projection,
queue for later). Latency of the legacy path is measured and budgeted — synchronous ACL
chains are how strangler architectures rediscover the distributed monolith.

## Legacy-side strangler façades

The mirror image: an implementation behind an *existing legacy interface* that delegates to
the new service, feature-flagged, translating outbound. Rules: smallest possible surface;
no new business logic (a façade that "fixes" data on the way through hides a parity
deviation); flags default OFF; the façade dies with the increment that removes the legacy
caller.

## Retirement

Every ACL and façade records its retirement condition at birth ("removable when increment
7 moves credit data into Orders"). Review at each G3; an ACL nobody can name a retirement
condition for is a permanent integration decision requiring an explicit decision-log entry.

## When NOT to build an ACL

Conformist (adopt the upstream model as-is) is cheaper when the upstream is generic and
stable (payment gateway SDK, identity provider) and its model is not entering your core
domain. Separate Ways (duplicate a little data/logic) beats an ACL whose translation map
would be trivial and whose runtime coupling would be real. Reserve full ACLs for edges
where the legacy model would otherwise contaminate a context you care about.
