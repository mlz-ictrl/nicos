#!/usr/bin/env python3
"""Fetch a Gerrit change's detail (incl. patchset refs) plus its review and
robot comments. Read-only, works anonymously against forge.frm2.tum.de.

Human comment threads whose last message has unresolved: false (i.e.
already-settled discussions) are dropped. Robot comments are regenerated
on every push, so only findings from the current (latest) patchset are
kept; older-patchset findings are superseded and omitted.

Usage: fetch_gerrit.py <change-number>
"""

import json
import sys
import urllib.error
import urllib.request

GERRIT_URL = "https://forge.frm2.tum.de/review"


def fetch(change, endpoint):
    url = f"{GERRIT_URL}/changes/{change}/{endpoint}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            body = resp.read()
    except urllib.error.HTTPError as err:
        print(f"error: HTTP {err.code} fetching {url}", file=sys.stderr)
        print(err.read().decode(errors="replace"), file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as err:
        print(f"error: failed to fetch {url}: {err.reason}", file=sys.stderr)
        sys.exit(1)

    # Gerrit prefixes every JSON response with )]}'\n to guard against XSS
    # sniffing; strip it (if present) before parsing.
    if body.startswith(b")]}'\n"):
        body = body[5:]
    try:
        return json.loads(body)
    except json.JSONDecodeError as err:
        print(f"error: invalid JSON from {url}: {err}", file=sys.stderr)
        sys.exit(1)


def _threads(items):
    """Group comments in one file by reply chain, as lists of comment ids."""
    by_id = {c["id"]: c for c in items}
    children = {}
    roots = []
    for c in items:
        parent = c.get("in_reply_to")
        if parent in by_id:
            children.setdefault(parent, []).append(c["id"])
        else:
            roots.append(c["id"])

    def collect(root):
        ids, stack = [], [root]
        while stack:
            cur = stack.pop()
            ids.append(cur)
            stack.extend(children.get(cur, []))
        return ids

    return [collect(root) for root in roots], by_id


def _effective_unresolved(comment, by_id):
    """A comment missing 'unresolved' defaults to false (orphan) or to its
    parent's value (reply) - see the CommentInput.unresolved docs. Human
    replies never target a robot comment's id in our workflow, so by_id
    (built from the comments endpoint alone) is always sufficient here."""
    if "unresolved" in comment:
        return comment["unresolved"]
    parent = by_id.get(comment.get("in_reply_to"))
    return _effective_unresolved(parent, by_id) if parent else False


def drop_resolved(comments_by_file):
    """Drop comment threads whose last message has unresolved: false."""
    result = {}
    for path, items in comments_by_file.items():
        threads, by_id = _threads(items)
        order = {c["id"]: i for i, c in enumerate(items)}
        keep = []
        for ids in threads:
            # 'updated' is when the comment was written, not edited: Gerrit
            # has no endpoint to edit a published comment's timestamp
            # (CommentInput.updated is "accepted but ignored"), so sorting
            # by it reproduces the documented chronological order. Ties
            # (seen in practice for comments posted in the same batch) break
            # on the API's own return order via 'order'.
            last = max((by_id[i] for i in ids), key=lambda c: (c.get("updated", ""), order[c["id"]]))
            if _effective_unresolved(last, by_id):
                keep.extend(by_id[i] for i in ids)
        if keep:
            result[path] = keep
    return result


def keep_latest_patchset(comments_by_file, patchset):
    """Robot findings are regenerated on every push; only the latest run matters.

    Human comments are deliberately not filtered by patchset here: unlike
    robot findings, an unresolved human thread stays actionable across later
    patchsets (Gerrit's own UI keeps carrying it forward too), so dropping it
    for not matching the latest patch_set would hide open discussion.
    """
    result = {}
    for path, items in comments_by_file.items():
        kept = [c for c in items if c.get("patch_set") == patchset]
        if kept:
            result[path] = kept
    return result


def main():
    if len(sys.argv) != 2:
        sys.exit(f"usage: {sys.argv[0]} <change-number>")
    change = sys.argv[1]

    detail = fetch(change, "detail?o=CURRENT_REVISION&o=ALL_REVISIONS")
    patchset = detail["revisions"][detail["current_revision"]]["_number"]
    comments = drop_resolved(fetch(change, "comments"))
    robotcomments = keep_latest_patchset(fetch(change, "robotcomments"), patchset)

    for label, data in [
        ("detail", detail),
        ("comments", comments),
        ("robotcomments", robotcomments),
    ]:
        print(f"=== {label} ===")
        print(json.dumps(data, indent=4))
        print()


if __name__ == "__main__":
    main()
