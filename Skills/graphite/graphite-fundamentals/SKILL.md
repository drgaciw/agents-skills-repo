---
name: graphite-fundamentals
description: >-
  Guides Graphite CLI (`gt`) workflows for stacked branches and PRs — init/trunk,
  checkout branch picker, `gt create` with stacked commits, folding branches, and
  reading stack state. Use when initializing Graphite, stacking work on existing
  PRs, splitting changes into reviewable slices, or the user mentions Graphite,
  `gt`, branch stacks, or stacked pull requests.
disable-model-invocation: false
---

# Graphite fundamentals

Official reference: [Graphite docs](https://graphite.com/docs).

## Preconditions

- Graphite CLI installed (`gt`).
- Repo has `gt init` completed (pick trunk — usually `main`).

## Initialize or reconfigure trunk

```bash
gt init
# Reset tracked branches if rebuilding stack metadata:
# gt init --reset
```

## Work on existing stack / pick parent PR

Interactive picker — choose the branch to stack on:

```bash
gt checkout
# Alias: gt co
```

Make changes, stage, then create the next stacked branch/commit:

```bash
gt create --all --message "feat(scope): short imperative description"
# Common aliases:
# gt create -a -m "message"
```

## Insert a branch mid-stack

Checked out on the branch that should be the **direct parent** of the new slice:

```bash
gt create --all --insert --message "chore(scope): inserted slice"
# Alias shortcut example from docs: gt c -aim "creating_a_branch_in_between"
```

## Slice work into stacked commits (pattern)

Prefer several small stacked branches/commits over one large PR:

```text
gt create --all --message 'add index for searching tasks'
# ... helper ...
gt create --all --message 'add helper function to search tasks'
# ... endpoint ...
gt create --all --message 'add endpoint to search tasks'
# ... UI ...
gt create --all --message 'add UI to display searched tasks'
```

Then push/stack PRs via `graphite-submit-sync` skill (`gt submit` / `gt submit --stack`).

## Checkpoint without an extra submitted PR (`gt fold`)

Merge the current branch into its parent locally (squash semantics for stack cleanup — see upstream docs):

```bash
gt fold
```

## Inspect stack metadata

Use Graphite commands such as:

```bash
gt log short
gt log long
```

(Exact subcommands evolve; confirm with `gt help` or docs if behavior differs.)

## Handoffs

| Goal | Skill |
|------|--------|
| Multi-phase / choose playbook explicitly | Prefer **`graphite-team-orchestrator`** + `graphite-team.yaml` |
| First init, trunk fixes, guarded `--reset` | `graphite-repo-bootstrap` |
| Push / open / update stacked PRs | `graphite-submit-sync` |
| Conflicts during restack / `gt modify` | `graphite-restack-recovery` |
