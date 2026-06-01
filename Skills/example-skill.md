---
name: summarize-changes
description: Summarizes recent git changes as a concise, human-readable changelog entry suitable for release notes or a team standup
---

Generate a concise summary of recent changes in this repository, suitable for a changelog entry or team standup update.

## Steps

1. Run `git log --oneline -20` to see the last 20 commits.
2. Run `git diff HEAD~5..HEAD --stat` (or adjust the range) to see which files changed most.
3. If `$ARGUMENTS` is provided, use it to narrow the scope — for example, if the user passed "since yesterday", use `git log --since="1 day ago" --oneline`.
4. Group the changes into logical categories: **Features**, **Bug Fixes**, **Refactoring**, **Dependencies**, **Other**.
5. Write a short paragraph (2-4 sentences) at the top giving the overall narrative of what changed and why it matters.

## Output Format

Produce the following structure:

---

**[Date range or version]**

_[2-4 sentence narrative summary of what changed and the overall theme of this batch of work.]_

**Features**
- Brief, plain-English description of each new capability added

**Bug Fixes**
- Brief description of each fix, including what was broken

**Refactoring / Internal**
- Notable structural changes that don't affect external behavior

**Dependencies**
- Any packages added, removed, or version-bumped

---

## Rules

- Write for a human reader, not a machine. Avoid commit hashes and jargon.
- Do not include trivial commits (e.g., "fix typo", "whitespace") unless they are the only commits.
- If a commit message is unclear, read the diff for that commit to understand what actually changed before describing it.
- Keep each bullet under ~120 characters.
- If there are no changes in a category, omit that section entirely.
- If `$ARGUMENTS` contains a specific version number or date range, incorporate it into the header.
