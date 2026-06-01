---
name: gitnexus-agent-exploring
description: >-
  Project skill for gitnexus-explorer + GitNexus MCP exploration. Use when mapping architecture,
  tracing execution flows, or answering "how does X work?" Pair with subagent gitnexus-explorer.
---

# GitNexus Agent — Exploring

This skill backs **`.cursor/agents/gitnexus-explorer.md`**. If you also have the global `gitnexus-exploring` skill from `npx gitnexus setup`, treat it as an extended reference—the workflows align.

## Preconditions

- GitNexus MCP is available; otherwise instruct the user to run `npx gitnexus setup`.
- Run `npx gitnexus analyze` when `gitnexus://repo/{name}/context` reports staleness.

## Workflow

1. `list_repos` when repo identity is ambiguous.
2. Read `gitnexus://repo/{name}/context`.
3. `query` for the user concept (hybrid search: BM25 + semantic + RRF).
4. `context` on the symbol that best answers the question.
5. Read `gitnexus://repo/{name}/process/{process}` for ordered traces.
6. Only then open raw source for detail.

## Checklist

- [ ] Context resource consulted for staleness + scale
- [ ] `query` executed with concrete nouns from the user question
- [ ] `context` on at least one anchor symbol
- [ ] Process resource used when ordering matters
- [ ] Hand off to impact/refactor subagents if scope shifts to changing code

## Primary tools

`list_repos`, `query`, `context`, optional `cypher` for bespoke graph paths.
