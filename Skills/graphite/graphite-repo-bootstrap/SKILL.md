---
name: graphite-repo-bootstrap
description: >-
  First-time and maintenance setup for Graphite in a Git repo — `gt init`,
  `gt repo init`, selecting or changing trunk with `--trunk`, and guarded use of
  `--reset`. Use when onboarding a repo to Graphite, fixing wrong trunk metadata,
  or repairing untracked stack state before stacking work.
disable-model-invocation: false
---

# Graphite repository bootstrap

Official reference: [CLI quick start](https://graphite.com/docs/cli-quick-start), [command reference — `gt init`](https://graphite.com/docs/command-reference).

## When to use this skill

Use before **authors** slice work if Graphite metadata is unknown, broken, or the repo never ran init.

## Enable Graphite in the repo

Two documented entry paths (upstream uses both wording patterns):

```bash
gt repo init
```

```bash
gt init
```

Both steer toward trunk selection (`main`, `master`, or team convention).

## Explicit trunk selection (non-interactive preference)

Pass trunk when callers must avoid prompts:

```bash
gt init --trunk main
```

(Adjust branch name per repository.)

## Change trunk branch

Re-run **`gt init`** and pick the correct trunk branch when the default was wrong ([docs — `gt init`](https://graphite.com/docs/command-reference)).

## Reset tracked branches (`--reset`) — gated

Untrack all branches Graphite is managing:

```bash
gt init --reset
```

**Require explicit human approval** before running: this erases tracked stack bookkeeping and strands users until stacks are reconstructed.

Typical approvals: sandbox repo, teammate confirmed metadata corruption, scripted recovery playbook.

## After bootstrap

Continue with **`graphite-fundamentals`** for day-to-day `gt checkout` / `gt create`; use **`graphite-submit-sync`** or **`graphite-restack-recovery`** as needed downstream.
