#!/usr/bin/env python3
"""Print the main classes a branch changed, for PIT's targetClasses.

  changed-classes.py --repo WORKTREE --base REF

Reads `git diff --no-renames --diff-filter=AM BASE...HEAD` (committed changes since the merge base) and prints the
fully qualified name of each added or modified `*.java` file under a `src/main/java/` directory, sorted and
comma-separated: `com.acme.orders.Pricer,com.acme.orders.Totals`. A deleted file is left out; a renamed file counts
as its new name. `package-info.java` and `module-info.java` hold no class and are left out. Test code lives under
`src/test/java/` and is never printed.

Pass the line to `gradle pitest -PpitTargets=<line>`. The build adds each class's nested classes (`Name$*`).

Exit 0 with the list, or with empty output when no main class changed (skip PIT then). Exit 2 when git or the
arguments fail (never empty on error).
"""
import argparse
import re
import subprocess
import sys

MAIN_SOURCE = re.compile(r"(?:^|/)src/main/java/(?P<path>.+)\.java$")
NOT_CLASSES = ("package-info", "module-info")


def changed_paths(repo, base):
    result = subprocess.run(
        ["git", "-C", repo, "diff", "--no-renames", "--diff-filter=AM", "--name-only", f"{base}...HEAD"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git diff exited {result.returncode}")
    return result.stdout.splitlines()


def class_name(path):
    match = MAIN_SOURCE.search(path)
    if match is None:
        return None
    parts = match.group("path").split("/")
    if parts[-1] in NOT_CLASSES:
        return None
    return ".".join(parts)


def changed_classes(paths):
    names = {class_name(path) for path in paths}
    return sorted(name for name in names if name is not None)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Print the main classes a branch changed, comma-separated.")
    parser.add_argument("--repo", required=True, help="git worktree to read")
    parser.add_argument("--base", required=True, help="base ref, for example origin/main")
    args = parser.parse_args(argv)
    try:
        paths = changed_paths(args.repo, args.base)
    except (OSError, RuntimeError) as error:
        print(f"changed-classes: git failed: {error}", file=sys.stderr)
        return 2
    classes = changed_classes(paths)
    if classes:
        print(",".join(classes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
