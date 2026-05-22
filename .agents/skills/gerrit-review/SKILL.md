---
name: gerrit-review
description: Fetch review comments for a Gerrit change, check out the patchset locally, and address the comments
---

## When to use

Use me when given a Gerrit change number (and optionally a patchset number) and
asked to look at its review comments and fix the code accordingly.

## How it works

The Gerrit instance is at `https://forge.frm2.tum.de/review`, project
`frm2/nicos/nicos`. Reading via its REST API works anonymously, no
credentials needed.

### 1. Fetch the change detail and comments

```
.agents/fetch_gerrit.py <CHANGE_NUMBER>
```

This prints three JSON sections: `detail` (change + patchset info),
`comments` (human review comments), and `robotcomments` (automated
findings).

Notes on interpreting the output:
- Under `detail`, each entry in `revisions` has a `_number` (patchset
  number) and a `ref` (the exact refspec to fetch, e.g.
  `refs/changes/60/39060/4`) - use that `ref` verbatim rather than computing
  it manually. If the user didn't specify a patchset, use the one referenced
  by `current_revision`.
- `comments`/`robotcomments` are keyed by file path; `/PATCHSET_LEVEL` holds
  general (not line-specific) comments.
- Each comment has `patch_set`, `line`/`range`, `message`, `author`, and
  `unresolved`. Filter to the patchset you checked out (or later ones the
  comment thread still applies to).
- `in_reply_to` chains a comment to the one it replies to - reconstruct the
  thread to get full context before deciding what's being asked.
- Skip threads where the *last* message in the chain has `unresolved: false`
  - those are already settled.
- `robotcomments` are automated findings (e.g. NICOS's own opencode-review,
  pylint, setupcheck CI jobs). Treat them as advisory/lower-priority
  compared to human reviewer comments.

### 2. Check out the patchset

```
git fetch origin <REF_FROM_DETAIL>
git checkout -b review/<CHANGE_NUMBER>/<PATCHSET_NUMBER> FETCH_HEAD
```

The `origin` remote should point to the repo on forge.frm2.tum.de.

### 3. Address the comments

For each unresolved thread, open the referenced file at the given line,
understand if it's an ask (a `\`\`\`suggestion` block in the message is a
literal proposed replacement) or just a problem statement, and make the
corresponding code change to fix it.

### 4. Wrap up

- **Important**: Don't amend/commit or push back to Gerrit without asking
  first - the user should review the diff and decide the commit structure
  before it goes back to review.
- Summarize which comments were addressed and how; flag any that need the
  user's clarification rather than guessing at intent.
- This skill can't mark threads "Resolved" in Gerrit itself. Mention that
  the user will need to handle comments in the Gerrit UI once they push
  the fix.
