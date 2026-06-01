# Skills

Reusable skills for Claude Code and Cursor. Each skill lives in its own subdirectory as a `SKILL.md` file.

## Format

```yaml
---
name: skill-name          # kebab-case identifier
description: >-           # one-line trigger hint (when to invoke this skill)
  What this skill does and when to use it.
disable-model-invocation: false   # optional Cursor field, ignored by Claude Code
---

# Skill Title

Skill body — workflow steps, checklists, tool reference, examples...
```

## Deploying to Claude Code

Skills are loaded from `.claude/commands/` (project) or `~/.claude/commands/` (global).

```powershell
# Single skill (copies the SKILL.md from its subdirectory)
Copy-Item "Skills\gitnexus\gitnexus-cli\SKILL.md" ".claude\commands\gitnexus-cli.md"

# Entire group — flatten into commands directory
Get-ChildItem "Skills\gitnexus" -Recurse -Filter "SKILL.md" | ForEach-Object {
  $name = $_.Directory.Name + ".md"
  Copy-Item $_.FullName ".claude\commands\$name"
}

# Global install
Get-ChildItem "Skills" -Recurse -Filter "SKILL.md" | ForEach-Object {
  $name = $_.Directory.Name + ".md"
  Copy-Item $_.FullName "$env:USERPROFILE\.claude\commands\$name"
}
```

## Deploying to Cursor

```powershell
# Single skill
Copy-Item "Skills\graphite\graphite-fundamentals\SKILL.md" `
  "$env:USERPROFILE\.cursor\skills\graphite-fundamentals\SKILL.md"

# Entire group (preserve subdirectory structure)
Copy-Item "Skills\graphite\*" "$env:USERPROFILE\.cursor\skills\" -Recurse
```

---

## Available Skills

### GitNexus — General Skills

For use directly in any Claude Code or Cursor session. Require the [GitNexus MCP server](https://gitnexus.dev).

| Skill | Directory | Description |
|-------|-----------|-------------|
| `gitnexus-guide` | `gitnexus/gitnexus-guide/` | Tool/resource/schema reference — start here |
| `gitnexus-cli` | `gitnexus/gitnexus-cli/` | CLI commands: `analyze`, `status`, `clean`, `wiki`, `list` |
| `gitnexus-exploring` | `gitnexus/gitnexus-exploring/` | Architecture questions and flow tracing |
| `gitnexus-debugging` | `gitnexus/gitnexus-debugging/` | Bug tracing via graph path analysis |
| `gitnexus-impact-analysis` | `gitnexus/gitnexus-impact-analysis/` | Blast-radius / safety analysis before edits |
| `gitnexus-pr-review` | `gitnexus/gitnexus-pr-review/` | PR diff review with per-symbol impact |
| `gitnexus-refactoring` | `gitnexus/gitnexus-refactoring/` | Rename, extract, split with graph due diligence |

### GitNexus — Agent-Paired Skills

These are loaded by the matching GitNexus subagent during its run. Each mirrors a general skill with agent-specific workflow notes.

| Skill | Directory | Paired Agent |
|-------|-----------|--------------|
| `gitnexus-agent-lead` | `gitnexus/agent-skills/gitnexus-agent-lead/` | `gitnexus-lead` |
| `gitnexus-agent-exploring` | `gitnexus/agent-skills/gitnexus-agent-exploring/` | `gitnexus-explorer` |
| `gitnexus-agent-debugging` | `gitnexus/agent-skills/gitnexus-agent-debugging/` | `gitnexus-debugger` |
| `gitnexus-agent-impact` | `gitnexus/agent-skills/gitnexus-agent-impact/` | `gitnexus-impact-analyst` |
| `gitnexus-agent-pr-review` | `gitnexus/agent-skills/gitnexus-agent-pr-review/` | `gitnexus-pr-reviewer` |
| `gitnexus-agent-refactor` | `gitnexus/agent-skills/gitnexus-agent-refactor/` | `gitnexus-refactor-architect` |

### Graphite — Stacked PR Workflow Skills

Require the [Graphite CLI](https://graphite.dev) (`gt`).

| Skill | Directory | Description |
|-------|-----------|-------------|
| `graphite-fundamentals` | `graphite/graphite-fundamentals/` | Core `gt` commands: init, checkout, create, fold, log |
| `graphite-repo-bootstrap` | `graphite/graphite-repo-bootstrap/` | First-time init, trunk config, guarded `--reset` |
| `graphite-restack-recovery` | `graphite/graphite-restack-recovery/` | Conflict resolution: `gt add`, `gt continue`, `gt abort` |
| `graphite-submit-sync` | `graphite/graphite-submit-sync/` | Publish stacks: `gt submit`, `gt ss`, `gt sync` |

### General

| Skill | Directory | Description |
|-------|-----------|-------------|
| `summarize-changes` | `example-skill.md` | Generate a changelog entry from recent git history |

---

## Adding a New Skill

1. Create `Skills/<group>/<skill-name>/SKILL.md` with frontmatter and content.
2. Add an entry to `../skills.json`.
3. Update this README table.
