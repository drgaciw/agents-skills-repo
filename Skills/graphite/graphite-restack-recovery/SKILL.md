---
name: graphite-restack-recovery
description: >-
  Recover from Graphite restack/`gt modify` conflicts using `gt add`, `gt continue`,
  `gt abort`, and full-stack repair sequences. Use when restacking fails with
  conflicts, Graphite prints conflict instructions, `gt sync`/`gt restack`
  stalls, or branches need to be reapplied cleanly.
disable-model-invocation: false
---

# Graphite restack conflict recovery

Official reference: [Restack branches](https://graphite.com/docs/restack-branches), [comparing Git and `gt`](https://graphite.com/docs/comparing-git-and-gt).

## When Graphite stops on conflicts

CLI typically shows your position in the stack and instructs:

1. Resolve conflicts in the working tree (edit files, preserve intent per branch).
2. Stage resolutions through Graphite:

```bash
gt add .
```

3. Continue the pending Graphite operation:

```bash
gt continue
# Sometimes used with shorthand from docs example:
gt continue -a
```

## Cancel the interrupted operation safely

When you must abandon the attempted restack/modify sequence:

```bash
gt abort
```

## Replay clean stack shape after resolving

Common repair chain once local graph is sane:

```bash
gt sync && gt restack && gt submit --stack
```

Ensure no uncommitted conflict markers remain before running.

## Operational guidance for AI agents

- Treat Graphite prompts as procedural state machines: **never** invent custom git commands mid-restack unless they match project safety rules.
- Prefer minimal fixes in the conflict slice; avoid refactoring unrelated directories while `gt continue` expects a narrowly scoped replay.
- If multiple sequential conflicts appear, resolve one layer completely (`gt continue` succeeds) before re-evaluating unrelated features.
- If stack metadata is fundamentally wrong (`gt checkout`/`gt init` mismatches trunk), escalate to humans after capturing `gt log short`/`gt log long` output — avoid destructive `--reset` without explicit confirmation.
