---
name: gitnexus-agent-lead
description: >-
  Orchestration skill for gitnexus-lead; pick specialist subagents and enforce MCP + analyze prerequisites.
---

# GitNexus Agent — Team Lead

Pairs with **`.cursor/agents/gitnexus-lead.md`**. Reference manifest: **`gitnexus-team.yaml`** at the kit root.

## Responsibilities

1. Validate MCP health (`list_repos`).
2. Enforce `npx gitnexus analyze` when staleness appears in resources.
3. Route work using the matrix in the lead agent file.
4. Avoid duplicated tool calls—pass structured notes between specialists (repo name, symbol list, scopes).

## Escalation

| Blocker | Action |
| --- | --- |
| No repos indexed | Instruct `npx gitnexus analyze`, then retry |
| Ambiguous symbol | Explorer clarifies before impact |
| HIGH or CRITICAL risk | Impact analyst documents before refactor |

## Checklist

- [ ] Correct specialist selected with a short rationale
- [ ] Staleness handled before deep queries
- [ ] Handoff brief lists concrete identifiers
