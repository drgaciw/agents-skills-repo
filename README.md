# Claude Code Agents & Skills Repository

This repository stores reusable **agents** and **skills** for [Claude Code](https://docs.anthropic.com/en/docs/claude-code). It serves as a central library you can pull from when setting up Claude Code on new projects or machines.

---

## Repository Structure

```
agents-skills-repo/
├── Agents/                  # Agent definition files (.md)
│   ├── README.md
│   └── example-agent.md
├── Skills/                  # Skill definition files (.md)
│   ├── README.md
│   └── example-skill.md
├── .claude/
│   └── settings.json        # Claude Code project settings for this repo
├── agents.json              # Registry index of all agents
├── skills.json              # Registry index of all skills
└── README.md                # This file
```

---

## What Are Agents?

Agents are sub-agents that Claude Code can spawn to handle specific tasks. Each agent has:

- A **name** and **description** that Claude uses to decide when to invoke it
- An optional **model** override (e.g., use Haiku for cheap, fast subtasks)
- Optional **tool restrictions** to limit what the agent can do
- A **system prompt** (the Markdown body) that defines behavior

Claude Code reads agents from the `.claude/agents/` directory of your project. Agents defined there are available as sub-agents during tasks.

## What Are Skills?

Skills are **slash commands** exposed in Claude Code's command palette. Each skill has:

- A **name** (becomes the `/skill-name` command)
- A **description** shown in the command palette
- A **body** with the prompt/instructions Claude executes when the skill is invoked

Skills live in `.claude/commands/` (project-level) or `~/.claude/commands/` (user-level).

---

## How to Add a New Agent

1. Create a new `.md` file in `Agents/` following the format in `Agents/example-agent.md`
2. Add the YAML frontmatter block at the top with `name`, `description`, and optionally `model` and `tools`
3. Write the system prompt as the Markdown body
4. Register it in `agents.json`
5. To deploy it to a project, copy the file into that project's `.claude/agents/` directory

```bash
# Deploy an agent to a project
cp Agents/my-agent.md /path/to/project/.claude/agents/my-agent.md
```

## How to Add a New Skill

1. Create a new `.md` file in `Skills/` following the format in `Skills/example-skill.md`
2. Add the YAML frontmatter with `name` and `description`
3. Write the skill instructions as the Markdown body
4. Register it in `skills.json`
5. To deploy it, copy the file to `.claude/commands/` (project) or `~/.claude/commands/` (global)

```bash
# Deploy a skill globally
cp Skills/my-skill.md ~/.claude/commands/my-skill.md

# Deploy a skill to a specific project
cp Skills/my-skill.md /path/to/project/.claude/commands/my-skill.md
```

---

## How Claude Code Picks Up Agents and Skills

### Agents
Claude Code automatically discovers agents placed in `.claude/agents/` relative to the project root. No additional configuration is needed — Claude will see them and decide when to delegate tasks to them based on their descriptions.

### Skills (Slash Commands)
- **Project-level**: `.claude/commands/*.md` — available only in that project
- **User-level**: `~/.claude/commands/*.md` — available in all projects for your user

After copying a skill file, the command `/skill-name` becomes available immediately in the Claude Code session.

---

## Recommended Workflow

### Setting Up a New Project

```bash
# 1. Navigate to your project
cd /path/to/my-project

# 2. Create the Claude directories
mkdir -p .claude/agents .claude/commands

# 3. Copy the agents you want
cp ~/agents-skills-repo/Agents/code-reviewer.md .claude/agents/
cp ~/agents-skills-repo/Agents/git-assistant.md .claude/agents/

# 4. Copy skills you want project-wide
cp ~/agents-skills-repo/Skills/run-tests.md .claude/commands/

# 5. Or deploy skills globally (once)
cp ~/agents-skills-repo/Skills/*.md ~/.claude/commands/
```

### Keeping the Registry Updated

After adding a new agent or skill file, update the corresponding registry:
- `agents.json` — add an entry with `name`, `description`, `file`, and any relevant tags
- `skills.json` — add an entry with `name`, `description`, `file`, and `command`

This makes it easy to search the library without opening individual files.

### Version Control Tips

- Commit agent and skill files to this repo with descriptive commit messages
- Use branches to experiment with new agents before merging to `main`
- Tag releases when you have a stable set you want to pin to specific projects

---

## Quick Reference

| Task | Command |
|------|---------|
| List all agents | `cat agents.json` |
| List all skills | `cat skills.json` |
| Deploy agent to project | `cp Agents/<name>.md <project>/.claude/agents/` |
| Deploy skill globally | `cp Skills/<name>.md ~/.claude/commands/` |
| Deploy skill to project | `cp Skills/<name>.md <project>/.claude/commands/` |

---

## Resources

- [Claude Code Documentation](https://docs.anthropic.com/en/docs/claude-code)
- [Sub-agents Guide](https://docs.anthropic.com/en/docs/claude-code/sub-agents)
- [Slash Commands Guide](https://docs.anthropic.com/en/docs/claude-code/slash-commands)
- [Settings Reference](https://docs.anthropic.com/en/docs/claude-code/settings)
