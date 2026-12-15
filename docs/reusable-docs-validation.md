# Reusable documentation and skills validation

This is an **optional, advisory GitHub Actions check** for repositories that edit Markdown docs, agent guidance or skills. Each project opts in by committing a caller workflow. It does not install skills, alter project runtime, change branch protection or replace any required checks. The standalone shared-repo workflow keeps its existing behavior.

## Add the check to a project

Put the following in a caller such as `.github/workflows/docs-guidance-validation.yml`. Replace `REVIEWED_FULL_COMMIT_SHA` with the 40-character commit published after maintainer review. Choose literal paths for that project; do not copy paths for folders it does not use.

```yaml
name: Documentation and skills validation

on:
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  docs:
    uses: drgaciw/agents-skills-repo/.github/workflows/reusable-docs-validation.yml@REVIEWED_FULL_COMMIT_SHA
    with:
      docs_paths: |
        README.md
        docs/
      skill_paths: |
        .agents/skills/
      agent_paths: |
        .claude/agents/
```

The source repository is public. The caller repository's Actions policy must allow the reusable workflow and its pinned checkout action. Use `pull_request`, not `pull_request_target`; keep `contents: read` and do not pass or inherit secrets. Do not pass a project credential, use a self-hosted runner, or add application setup to this job. There is no global switch for unrelated repositories or for non-GitHub CI.

## What the check does

- It uses only the caller's original PR event. The exact checked-out GitHub merge commit must have that event's base and head as its parents. An invalid event, missing checkout or mismatch fails rather than producing a classification.
- Inputs are case-sensitive, newline-separated relative Markdown file names or literal directories ending in `/`. No glob, regex, command or caller script is accepted. `docs_paths` defaults to `README.md` and `docs/`. `skill_paths` and `agent_paths` default to empty.
- It reads added/changed regular, non-executable UTF-8 Markdown as Git blob data. It checks allowed `SKILL.md` files, explicitly listed skill definitions, and agent Markdown definitions other than `README.md` for YAML frontmatter and a nonempty body. Skill names in `SKILL.md` must match their directory. It also rejects conflict markers, oversized files and invalid metadata.
- Deletions, renames, mixed/code changes, unsupported formats, top-level instruction entry points and changes inside `.github/` take the ordinary code review path. They cannot satisfy or exempt another job. The classification appears only in the check log; do not use it to disable existing jobs, checks or manual review. Markdown validates format, not intent, safety or correct agent behavior.

## Pin, verify and update

Use a reviewed **full commit SHA**, not `main`, a moving release tag, or a draft branch. Start with a draft caller in one repository. Verify that the check runs on the exact pilot head, that its log checks the expected file count for a known docs-only PR, and that a mixed change still uses ordinary code review and all existing gates. If a check cannot run, do not treat its absence as success. With the pilot verified, migrate further projects one caller PR at a time.

For a dependency/workflow update, review the shared diff and local fixture results, then change the pin in one pilot PR before updating other callers. A rollback is a normal PR that re-pins the last reviewed SHA or removes the new caller. Neither path changes branch protection. The same-repository conformance workflow intentionally uses a relative reference to exercise this checkout in GitHub Actions; do not copy that reference into another project.

## Maintainer conformance

Run `actionlint .github/workflows/reusable-docs-validation.yml .github/workflows/reusable-docs-conformance.yml` and `python -I .github/scripts/test_reusable_docs_validation.py` in a reviewed local checkout with PyYAML 6.0.3 available. The fixture script creates synthetic Git histories to verify classification and malformed inputs; the hosted smoke call does not run that script or other checked-out repository code.

Reference: [GitHub reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows).
