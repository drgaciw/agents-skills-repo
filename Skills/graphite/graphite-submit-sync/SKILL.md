---
name: graphite-submit-sync
description: >-
  Pushes Graphite-managed branches and syncs stacked PRs using `gt submit`,
  `--stack`, `gt ss`, and `gt sync` including update-only workflows. Use when
  the user wants to publish PRs, refresh a stack against trunk, integrate remote
  changes, or says submit/sync/stack PRs with Graphite.
disable-model-invocation: false
---

# Graphite submit and sync

Official reference: [Create and submit PRs](https://graphite.com/docs/create-submit-prs), [cheatsheet](https://graphite.com/docs/cheatsheet).

## Pull trunk changes and tidy stack (`gt sync`)

Run when integrating upstream/trunk or cleaning merged branches Graphite-side:

```bash
gt sync
```

## Submit current branch PR

Creates or updates the PR for the checked-out Graphite branch and pushes:

```bash
gt submit
```

Expect output validating the stack, listing branches prepared for submission, then PR links.

## Submit the whole stack

Push and open/update PRs for the stacked branches above (and typically including) current:

```bash
gt submit --stack
```

Abbreviation used in docs:

```bash
gt ss
```

## Only update existing PR bodies/metadata (no new PRs)

```bash
gt submit --stack --update-only
gt ss -u
```

## Typical “ship after rebase/conflict-fix” combo

Often paired with restack/recovery workflows:

```bash
gt sync && gt restack && gt submit --stack
```

(Run only after conflicts are resolved; see `graphite-restack-recovery`.)

## Guardrails for agents

- Prefer `gt` over raw `git push` when the repo is Graphite-initialized — preserves stack metadata parent/child ordering.
- After structural stack edits, verify with `gt log short` (or equivalent) before mass-submitting.
- If submit fails validation, fix stack shape locally first (`graphite-restack-recovery`), then retry submit.
