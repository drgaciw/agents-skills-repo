---
name: characterization-testing
description: >-
  Pin the current behavior of legacy code with characterization (golden master/approval)
  tests before refactoring or migrating it, and use the same suite to prove behavioral
  parity afterward. Use before any migration increment, when test coverage is absent, or
  when proving old and new paths behave identically. Triggers: characterization test,
  golden master, approval test, pin behavior, parity test, legacy test harness.
---

# Characterization Testing

A characterization test records what the system *does*, not what it *should* do. On a
legacy migration it is the safety net that makes every other step reversible: pin first,
change second, diff third.

## Doctrine

1. **The code is the spec.** Assert actual current output, even when it is obviously wrong.
   Wrong-but-pinned behavior goes to `known-oddities.md` for a business decision; a test
   that asserts the "correct" value is a silent behavior change smuggled into a migration.
2. **Pin at the seams you will cut.** Test at the same granularity the strangler seam uses:
   HTTP-level pins for gateway seams, interface-level pins for façade seams, message pins
   for messaging seams. Parity is then a like-for-like diff.
3. **Coverage follows risk, not lines.** Pin exhaustively where the parity gate needs
   proof: every endpoint in the increment scope × (happy, each error class, boundary
   values, legacy magic values like `-1`, `""`, `"N/A"`, nulls).

## Techniques for legacy Java/Spring

- **HTTP golden master:** drive the running monolith (Testcontainers or a test profile)
  with recorded/constructed requests; snapshot status, headers-of-interest, canonicalized
  body. Store snapshots in VCS; a parity run replays against the new path and diffs.
- **Approval tests** (ApprovalTests-java or hand-rolled snapshot files) for complex outputs:
  generated documents, exports, calculation-grid results.
- **Database-effect pins:** after each pinned action, capture the resulting rows
  (canonical ordering, volatile columns masked) — behavior includes what got persisted.
- **Message pins:** capture emitted messages (embedded broker or test listener), canonical
  JSON, masked timestamps/ids.
- **Sprout-and-pin for unreachable logic:** when logic is buried in a 2,000-line method,
  pin the method's observable effects from the nearest testable seam rather than refactoring
  first — refactoring before pinning inverts the safety order.
- **Production-derived cases:** where logs/DB history are available, harvest real input
  distributions — legacy behavior lives in the weird 2% real users send, not in synthetic
  happy paths.

## Determinism (where pins usually rot)

Mask or control: clock (`Clock` injection or a canonicalizer masking timestamps), sequence/
UUID generation, iteration order of hash-based collections, locale/timezone (pin explicitly
— legacy code is riddled with default-locale bugs you must preserve), and external calls
(WireMock stubs recorded from the legacy's real dependencies).

## Parity protocol (gate G3)

1. Freeze the pinned suite (tag it); the same suite must run against both paths unmodified.
2. Run old path (flag OFF) — must be green (proves the pins still hold).
3. Run new path (flag ON) — diff per pin: identical / deviation.
4. Every deviation is a failure unless matched to a decision-log entry approving it as an
   intentional change. Compile `parity-<increment>.md` with GO/NO-GO.

## Output conventions

Suites live under `legacy-tests/characterization/<increment>/` (or the project's test root)
named `Pin_<Seam>_<Behavior>`; snapshots beside them; every suite has a manifest listing
pinned behaviors ↔ test classes so the pin report is generatable.
