#!/usr/bin/env python3
"""Run one git command in a factory worktree, so one permission rule can allow it safely.

  git-safe.py <worktree> <verb> [args ...]

<worktree> is the top of a git worktree inside a folder named <repo>.factory (the build's worktrees).
<verb> is one of: add, commit, merge, status, diff, log, show. No push, no fetch, no reset, no checkout.
`merge` is there so the builder can merge the base branch into the ticket's branch and resolve a conflict.
An argument that writes a file outside git (--output) is refused.

A wildcard permission rule such as `Bash(git -C *.factory/* commit *)` also matches
`git -C x.factory/y push origin commit`, because `*` matches spaces. A rule on this script's exact
path cannot be stretched that way: the script checks the verb itself.

Exit: git's own code when it runs; 2 when the script refuses.
"""
import os
import subprocess
import sys

VERBS = ("add", "commit", "merge", "status", "diff", "log", "show")


def refuse(message):
    print(f"git-safe: {message}", file=sys.stderr)
    return 2


def main(argv):
    if len(argv) < 3:
        return refuse("usage: git-safe.py <worktree> <verb> [args ...]")
    worktree, verb, args = argv[1], argv[2], argv[3:]
    if verb not in VERBS:
        return refuse(f"verb {verb!r} is not allowed; allowed: {', '.join(VERBS)}")
    if any(a.startswith("--output") for a in args):
        return refuse("--output writes a file outside git; not allowed")
    path = os.path.realpath(worktree)
    if not any(part.endswith(".factory") for part in path.split(os.sep)):
        return refuse(f"{worktree} is not inside a <repo>.factory folder")
    top = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode != 0 or os.path.realpath(top.stdout.strip()) != path:
        return refuse(f"{worktree} is not the top of a git worktree")
    return subprocess.run(["git", "-C", path, verb, *args]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
