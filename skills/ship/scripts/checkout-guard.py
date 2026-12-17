#!/usr/bin/env python3
"""Prove that a builder turn left a repo's main checkout alone.

  checkout-guard.py snapshot <repo> <state.json>    before the builder turn
  checkout-guard.py check    <repo> <state.json>    after it
  checkout-guard.py accept   <repo> <state.json>    the human said the reported changes are theirs

The builder works in the ticket's worktree, a separate checkout beside <repo>. Its card says so, but a
card is only asked; this script reads the facts. `snapshot` records the main checkout's HEAD, its
branch, a hash of every file git reports as changed or untracked, and a hash of the repo's git config and
hooks (a config line or a hook can run any command the next time git runs); the config's `[branch "…"]`
sections are left out, because each new worktree's branch writes its tracking there. `check` compares the checkout to
that record, so work the person had in progress before the turn is never reported, and a second edit
to a file that was already changed is.

`check` prints `CHECKOUT: SAME`, or `CHECKOUT: CHANGED` and one `- <what>` line per difference.
Ignored files (the job files in .ship among them) and commits in a worktree are not differences.
`accept` records the reported differences in the state file's `accepted` list and makes the checkout as it
is now the new record. It is a command of its own, so that a host that asks before it runs a command
asks the human here.

Exit: 0 same or snapshot written, 1 changed, 2 usage error, not a git checkout, or no state file.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

USAGE = "usage: checkout-guard.py snapshot|check|accept <repo> <state.json>"


class NotACheckout(Exception):
    pass


def git(repo, *args):
    result = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", repo, *args], capture_output=True)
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


BRANCH_SECTION = re.compile(r'^\s*\[\s*branch\s+"[^"]*"\s*\]', re.IGNORECASE)
SECTION = re.compile(r"^\s*\[")


def config_hash(path):
    """The git config's hash, without its `[branch "…"]` sections: `git worktree add -b` writes a branch's
    tracking there for every new worktree, and those keys run no command."""
    if not os.path.exists(path):
        return "deleted"
    kept, in_branch = [], False
    with open(path, "rb") as f:
        for line in f.read().decode(errors="surrogateescape").splitlines():
            if SECTION.match(line):
                in_branch = bool(BRANCH_SECTION.match(line))
            if not in_branch:
                kept.append(line)
    return hashlib.sha256("\n".join(kept).encode(errors="surrogateescape")).hexdigest()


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
    common = git(top, "rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip()
    hooks = os.path.join(common, "hooks")
    files[".git/config"] = config_hash(os.path.join(common, "config"))
    for name in [os.path.join("hooks", h) for h in (sorted(os.listdir(hooks)) if os.path.isdir(hooks) else [])]:
        files[".git/" + name] = file_hash(os.path.join(common, name))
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
        if path.startswith(".git/"):
            what = "git config or hook changed"
        elif old is None:
            what = "deleted" if new == "deleted" else "new or changed"
        elif new is None:
            what = "was changed before the turn, now matches HEAD"
        else:
            what = "changed again"
        lines.append(f"{path}: {what}")
    return lines


def main(argv):
    if len(argv) != 4 or argv[1] not in ("snapshot", "check", "accept"):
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
    if verb == "accept":
        before = None
        if os.path.isfile(state_path):
            with open(state_path) as f:
                before = json.load(f)
        lines = differences(before, now) if before else ["a builder turn ran with no snapshot"]
        now["accepted"] = ((before or {}).get("accepted") or []) + lines
        os.makedirs(os.path.dirname(os.path.abspath(state_path)), exist_ok=True)
        with open(state_path, "w") as f:
            json.dump(now, f, indent=1)
        print("CHECKOUT: ACCEPTED")
        for line in lines:
            print(f"- {line}")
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
