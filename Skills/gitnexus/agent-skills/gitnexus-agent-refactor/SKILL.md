---
name: gitnexus-agent-refactor
description: >-
  Project skill for gitnexus-refactor-architect; rename/extract flows with dry-run rename + detect_changes verification.
---

# GitNexus Agent — Refactoring

Pairs with **`.cursor/agents/gitnexus-refactor-architect.md`**. Global mirror: `gitnexus-refactoring`. This skill covers **mutating** files via normal editor flows after graph due diligence.

## Rename workflow

1. `impact` upstream + `context` for collisions/alternate bindings.
2. `rename` with `dry_run: true` and inspect graph versus AST proposals.
3. Apply with `dry_run: false` only when confidence is acceptable.
4. `detect_changes` after edits; run tests the parent agent provides.

## Extract or split workflow

1. `context` to understand neighbor symbols.
2. `impact` for external callers.
3. Perform extraction with standard edits.
4. `detect_changes` to confirm scope.

## Checklist

- [ ] Dependents enumerated before mechanical edits
- [ ] Rename dry-run reviewed
- [ ] Post-change verification via `detect_changes`
- [ ] Tests or manual verification plan communicated

## Primary tools

`impact`, `rename`, `detect_changes`, `context`, `query`, optional `cypher`.
