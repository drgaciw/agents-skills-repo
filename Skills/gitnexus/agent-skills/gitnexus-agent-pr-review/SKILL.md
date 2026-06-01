---
name: gitnexus-agent-pr-review
description: >-
  Project skill for gitnexus-pr-reviewer; map PR diffs to processes and d=1 dependents via detect_changes + impact.
---

# GitNexus Agent — PR Review

Pairs with **`.cursor/agents/gitnexus-pr-reviewer.md`**. Global mirror: `gitnexus-pr-review`.

## Workflow

1. Ensure a diff is available (parent may use `gh pr diff` or git range commands).
2. `detect_changes` with PR-appropriate scope (`compare`, `staged`, or similar per GitNexus capabilities).
3. For each material symbol, run `impact` upstream; highlight d=1 callers missing from the diff.
4. Use `context` for nuanced caller or callee stories.
5. Output blocking versus non-blocking findings plus targeted test ideas.

## Checklist

- [ ] Diff mapped to processes
- [ ] d=1 dependents reconciled with PR hunks
- [ ] Risk tier assigned with evidence
- [ ] Follow-ups cite symbols and paths, not vague areas

## Primary tools

`detect_changes`, `impact`, `context`, `query`.
