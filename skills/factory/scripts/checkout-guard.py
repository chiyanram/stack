#!/usr/bin/env python3
"""Prove that a builder turn left a repo's main checkout alone.

  checkout-guard.py snapshot <repo> <state.json>    before the builder turn
  checkout-guard.py check    <repo> <state.json>    after it

The builder works in the ticket's worktree, a separate checkout beside <repo>. Its card says so, but a
card is only asked; this script reads the facts. `snapshot` records the main checkout's HEAD, its
branch and a hash of every file git reports as changed or untracked. `check` compares the checkout to
that record, so work the person had in progress before the turn is never reported, and a second edit
to a file that was already changed is.

`check` prints `CHECKOUT: SAME`, or `CHECKOUT: CHANGED` and one `- <what>` line per difference.
Ignored files (the job files in .factory among them) and commits in a worktree are not differences.

Exit: 0 same or snapshot written, 1 changed, 2 usage error, not a git checkout, or no state file.
"""
import hashlib
import json
import os
import subprocess
import sys

USAGE = "usage: checkout-guard.py snapshot|check <repo> <state.json>"


class NotACheckout(Exception):
    pass


def git(repo, *args):
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if result.returncode != 0:
        raise NotACheckout(result.stderr.decode(errors="replace").strip())
    return result.stdout


def file_hash(path):
    if os.path.islink(path):
        return "link:" + os.readlink(path)
    if os.path.isdir(path):
        return "dir"
    if not os.path.exists(path):
        return "deleted"
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_state(repo):
    top = git(repo, "rev-parse", "--show-toplevel").decode().strip()
    head = subprocess.run(["git", "-C", top, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True)
    branch = subprocess.run(["git", "-C", top, "symbolic-ref", "-q", "--short", "HEAD"], capture_output=True)
    status = git(top, "status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all")
    files = {}
    for entry in status.split(b"\0"):
        if len(entry) > 3:
            path = entry[3:].decode(errors="surrogateescape")
            files[path] = file_hash(os.path.join(top, path))
    return {
        "head": head.stdout.decode().strip() or "no commit",
        "branch": branch.stdout.decode().strip() or "detached",
        "files": files,
    }


def differences(before, after):
    lines = []
    if (before["head"], before["branch"]) != (after["head"], after["branch"]):
        lines.append(
            f"HEAD: was {before['head'][:9]} on {before['branch']}, now {after['head'][:9]} on {after['branch']}"
        )
    for path in sorted(set(before["files"]) | set(after["files"])):
        old, new = before["files"].get(path), after["files"].get(path)
        if old == new:
            continue
        if old is None:
            what = "deleted" if new == "deleted" else "new or changed"
        elif new is None:
            what = "was changed before the turn, now matches HEAD"
        else:
            what = "changed again"
        lines.append(f"{path}: {what}")
    return lines


def main(argv):
    if len(argv) != 4 or argv[1] not in ("snapshot", "check"):
        print(USAGE, file=sys.stderr)
        return 2
    verb, repo, state_path = argv[1:]
    try:
        now = read_state(repo)
    except NotACheckout as error:
        print(f"checkout-guard: {repo} is not a git checkout: {error}", file=sys.stderr)
        return 2
    if verb == "snapshot":
        with open(state_path, "w") as f:
            json.dump(now, f, indent=1)
        return 0
    if not os.path.isfile(state_path):
        print(f"checkout-guard: no snapshot at {state_path}; take one before the builder turn", file=sys.stderr)
        return 2
    with open(state_path) as f:
        before = json.load(f)
    lines = differences(before, now)
    if not lines:
        print("CHECKOUT: SAME")
        return 0
    print("CHECKOUT: CHANGED")
    for line in lines:
        print(f"- {line}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
