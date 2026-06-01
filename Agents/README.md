# Agents

Reusable subagents for Claude Code (and Cursor). Each `.md` file contains a YAML frontmatter block followed by a system prompt.

## Format

```yaml
---
name: agent-name                    # kebab-case identifier
description: >-                     # one-line routing hint (Claude reads this to decide when to invoke)
  What this agent does and when to use it.
model: claude-sonnet-4-6            # or "inherit" to use the parent model
tools: [Read, Grep, Glob, Bash]     # Claude Code tools to allow (omit for all)
readonly: true                      # optional: Cursor-specific hint, no effect in Claude Code
color: purple                       # optional: Cursor UI color, ignored by Claude Code
---

Your system prompt goes here...
```

## Deploying to Claude Code

Copy an agent file into `.claude/agents/` in your project:

```powershell
# Single agent
Copy-Item "Agents/gitnexus/gitnexus-lead.md" ".claude/agents/"

# Entire group
Copy-Item "Agents/graphite\*" ".claude/agents\"

# All agents (excluding READMEs)
Get-ChildItem "Agents" -Recurse -Filter "*.md" | Where-Object { $_.Name -ne "README.md" } |
  Copy-Item -Destination ".claude/agents/"
```

## Deploying to Cursor

```powershell
Copy-Item "Agents\gitnexus\gitnexus-lead.md" "$env:USERPROFILE\.cursor\agents\"
```

---

## Available Agents

### GitNexus — Graph-Assisted Codebase Intelligence

Requires the [GitNexus MCP server](https://gitnexus.dev). Start with `gitnexus-lead` for multi-step workflows.

| Agent | File | Description |
|-------|------|-------------|
| `gitnexus-lead` | `gitnexus/gitnexus-lead.md` | Orchestrator — routes to the right specialist |
| `gitnexus-explorer` | `gitnexus/gitnexus-explorer.md` | Architecture questions and flow tracing (read-only) |
| `gitnexus-debugger` | `gitnexus/gitnexus-debugger.md` | Localizes failures via graph path analysis (read-only) |
| `gitnexus-impact-analyst` | `gitnexus/gitnexus-impact-analyst.md` | Blast-radius / risk analysis before edits (read-only) |
| `gitnexus-refactor-architect` | `gitnexus/gitnexus-refactor-architect.md` | Graph-guided renames, extractions, and splits |
| `gitnexus-pr-reviewer` | `gitnexus/gitnexus-pr-reviewer.md` | PR diff review with per-symbol impact (read-only) |

### Graphite — Stacked PR Workflows

Requires the [Graphite CLI](https://graphite.dev). These agents manage the full stacked-PR lifecycle.

| Agent | File | Description |
|-------|------|-------------|
| `graphite-team-orchestrator` | `graphite/graphite-team-orchestrator.md` | Orchestrator — picks the right phase agent |
| `graphite-repo-bootstrap` | `graphite/graphite-repo-bootstrap.md` | Initializes / repairs Graphite in a repo |
| `graphite-stack-author` | `graphite/graphite-stack-author.md` | Creates and shapes stacked branches locally |
| `graphite-stack-ship` | `graphite/graphite-stack-ship.md` | Publishes stacks to remote (`gt submit` / `gt sync`) |
| `graphite-stack-surgeon` | `graphite/graphite-stack-surgeon.md` | Repairs conflicted restacks |

### General

| Agent | File | Description |
|-------|------|-------------|
| `code-reviewer` | `example-agent.md` | Code review with severity-ranked findings |

---

## Adding a New Agent

1. Create a `.md` file in the appropriate subdirectory (or create a new one for a new group).
2. Add YAML frontmatter and a system prompt.
3. Add an entry to `../agents.json`.
4. Update this README table.
