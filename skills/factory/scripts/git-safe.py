#!/usr/bin/env python3
"""Run one git command in a factory worktree, so one permission rule can allow it safely.

  git-safe.py <worktree> <verb> [args ...]

<worktree> is the top of a linked git worktree in the folder <repo>.factory beside its repo's main checkout
(the build's worktrees).
<verb> is one of: add, commit, merge, status, diff, log, show. No push, no fetch, no reset, no checkout.
`merge` is there so the builder can merge the base branch into the ticket's branch and resolve a conflict.
Refused: an argument that writes a file outside git (--output); a commit or a merge that skips the repo's
hooks (--no-verify, or -n on a commit); a merge strategy by name (-s runs a `git-merge-<name>` program from
PATH); and --no-index and --ext-diff, which read files or run a program outside the repo.
git runs with core.fsmonitor off, so a config line cannot run a command through this script.

A wildcard permission rule such as `Bash(git -C *.factory/* commit *)` also matches
`git -C x.factory/y push origin commit`, because `*` matches spaces. A rule on this script's exact
path cannot be stretched that way: the script checks the verb itself.

Exit: git's own code when it runs; 2 when the script refuses.
"""
import os
import re
import subprocess
import sys

VERBS = ("add", "commit", "merge", "status", "diff", "log", "show")


def refuse(message):
    print(f"git-safe: {message}", file=sys.stderr)
    return 2


def skips_hooks(verb, args):
    """True when a commit or merge would skip the repo's hooks. `-n` means --no-verify only on a commit."""
    if verb not in ("commit", "merge"):
        return False
    takes_value, skip = "mFCct", False
    for arg in args:
        if skip:
            skip = False
        elif arg == "--":
            break
        elif arg.startswith("--no-v") and "--no-verify".startswith(arg):
            return True  # git takes a shortened option name: --no-veri skips the hooks too
        elif arg in ("--message", "--file", "--reuse-message", "--reedit-message", "--template"):
            skip = True
        elif arg.startswith("-") and not arg.startswith("--"):
            for i, flag in enumerate(arg[1:], 1):
                if flag in takes_value:
                    skip = i == len(arg) - 1
                    break
                if flag == "n" and verb == "commit":
                    return True
    return False


def main(argv):
    if len(argv) < 3:
        return refuse("usage: git-safe.py <worktree> <verb> [args ...]")
    worktree, verb, args = argv[1], argv[2], argv[3:]
    if verb not in VERBS:
        return refuse(f"verb {verb!r} is not allowed; allowed: {', '.join(VERBS)}")
    if any(a.startswith("--output") for a in args):
        return refuse("--output writes a file outside git; not allowed")
    if verb == "merge" and any(a == "--strategy" or a.startswith("--strategy=") or re.match(r"-[A-Za-rt-z]*s", a) for a in args):
        return refuse("a merge strategy by name runs a program from PATH; not allowed")
    if any(a in ("--no-index", "--ext-diff") for a in args):
        return refuse("--no-index and --ext-diff reach outside the repo; not allowed")
    if skips_hooks(verb, args):
        return refuse("the repo's hooks run on every commit and merge; --no-verify is not allowed. Fix what the hook reports")
    path = os.path.realpath(worktree)
    git = ["git", "-c", "core.fsmonitor=false", "-C", path]
    top = subprocess.run([*git, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode != 0 or os.path.realpath(top.stdout.strip()) != path:
        return refuse(f"{worktree} is not the top of a git worktree")
    listed = subprocess.run([*git, "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout.splitlines()
    main = os.path.realpath(listed[0][len("worktree "):]) if listed and listed[0].startswith("worktree ") else ""
    if not main or os.path.dirname(path) != main + ".factory":
        return refuse(f"{worktree} is not a worktree in the <repo>.factory folder beside its repo")
    return subprocess.run([*git, verb, *args]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
