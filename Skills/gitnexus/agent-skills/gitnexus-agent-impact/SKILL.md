---
name: gitnexus-agent-impact
description: >-
  Project skill for gitnexus-impact-analyst: upstream blast radius, detect_changes pairing, risk tiers.
---

# GitNexus Agent — Impact Analysis

Pairs with **`.cursor/agents/gitnexus-impact-analyst.md`**. Global mirror: `gitnexus-impact-analysis`.

## Workflow

1. Identify target symbols or rely on `detect_changes` output.
2. `impact` with `direction: upstream` (dependents) unless the question explicitly needs downstream callees.
3. Summarize **d=1** first (direct WILL BREAK), then deeper tiers with confidence commentary.
4. `detect_changes` to align textual edits with impacted processes when a diff exists.
5. Assign LOW/MEDIUM/HIGH/CRITICAL with reasons (fan-in size, critical domains).

## Checklist

- [ ] Upstream impact captured with explicit depth commentary
- [ ] Diff mapped via `detect_changes` when relevant
- [ ] Critical domains (auth, payments, data integrity) flagged when touched
- [ ] Hand off to the refactor agent with a concrete symbol list if the user wants edits

## Primary tools

`impact`, `detect_changes`, `context`, `query`.
