---
name: gitnexus-agent-debugging
description: >-
  Project skill for gitnexus-debugger + GitNexus MCP bug hunting with query/context/process
  traces and detect_changes for regressions.
---

# GitNexus Agent — Debugging

Pairs with **`.cursor/agents/gitnexus-debugger.md`**. Global mirror: `gitnexus-debugging`.

## Workflow

1. Capture symptom keywords (exception text, endpoint, feature area).
2. `query` to recover candidate flows/symbols.
3. `context` on suspects; note callers, callees, and IO hints.
4. For regressions, `detect_changes` to connect edits to processes.
5. `cypher` only if you need a constrained multi-hop path other tools cannot express.

## Patterns

| Signal | MCP move |
| --- | --- |
| Stack frame | `context` on top frame symbol |
| New failure after edits | `detect_changes` + `context` |
| Sporadic / timeout | `context` for outbound network or storage calls |

## Checklist

- [ ] Symptom translated into graph search terms
- [ ] `query` + `context` executed before unstructured file spelunking
- [ ] Regression path checked with `detect_changes` when applicable
- [ ] Clear hypothesis and evidence returned to the parent agent

## Primary tools

`query`, `context`, `detect_changes`, optional `cypher`.
