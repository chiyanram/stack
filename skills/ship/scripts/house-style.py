#!/usr/bin/env python3
"""Fail when a branch adds code that breaks a house rule a check can see, in any repo.

  house-style.py --repo WORKTREE --base REF

Reads the lines `git diff BASE...HEAD` adds and reports each one that breaks a rule below. A repo with
java-guardrails also has some of these as build checks; this one runs in every Ship job, with or without them.

  test source   a JUnit or Hamcrest assertion (import or call)          → AssertJ: assertThat(...), assertThatThrownBy(...)
  Java/Kotlin   JSON in a one-line string with escaped quotes            → a text block, formatted as JSON

Each finding is one line, `file:line: <what> — <how to fix>`, then a summary line.
Exit 0 when nothing breaks a rule, 1 when something does, 2 when git or the arguments fail (never clean on error).
"""
import argparse
import re
import subprocess
import sys

CODE = (".java", ".kt", ".groovy")
TEST_DIRS = re.compile(r"(^|/)src/(test|integrationTest|testFixtures)/")
ASSERTJ = "use AssertJ: assertThat(actual).isEqualTo(expected), assertThatThrownBy(() -> ...).isInstanceOf(...)"
TEXT_BLOCK = 'write the JSON as a text block ("""), one field per line, formatted as JSON'
RULES = (
    (
        "test",
        re.compile(r"\bimport\s+(static\s+)?(org\.junit\.jupiter\.api\.Assertions|org\.junit\.Assert|org\.hamcrest)\b"),
        "JUnit or Hamcrest assertion imported",
        ASSERTJ,
    ),
    (
        "test",
        re.compile(
            r"(?<![\w.])(Assertions\.|Assert\.)?assert(Equals|NotEquals|True|False|Null|NotNull|Same|NotSame|"
            r"ArrayEquals|IterableEquals|LinesMatch|Throws|ThrowsExactly|DoesNotThrow|Timeout|All|InstanceOf)\s*\("
        ),
        "JUnit assertion",
        ASSERTJ,
    ),
    ("code", re.compile(r'"\s*[\[{]\s*\\"|\\"[\w.$-]+\\"\s*:'), "JSON in an escaped one-line string", TEXT_BLOCK),
)


def added_lines(repo, base):
    """(path, line number, text) for each line the branch adds since its merge base with BASE."""
    diff = subprocess.run(
        ["git", "-C", repo, "diff", "--no-color", "--no-ext-diff", "-U0", f"{base}...HEAD"],
        capture_output=True,
        text=True,
    )
    if diff.returncode != 0:
        raise RuntimeError(diff.stderr.strip() or "git diff failed")
    path, number = None, 0
    for line in diff.stdout.splitlines():
        if line.startswith("+++ "):
            path = None if line[4:] == "/dev/null" else line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("@@"):
            number = int(re.match(r"@@ -\S+ \+(\d+)", line)[1])
        elif line.startswith("+") and path:
            yield path, number, line[1:]
            number += 1


def findings(lines):
    for path, number, text in lines:
        if not path.endswith(CODE) or text.lstrip().startswith(("//", "*", "/*")):
            continue
        for scope, pattern, what, fix in RULES:
            if scope == "test" and not TEST_DIRS.search(path):
                continue
            if pattern.search(text):
                yield f"{path}:{number}: {what} — {fix}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--base", required=True)
    args = parser.parse_args(argv)
    try:
        found = list(findings(added_lines(args.repo, args.base)))
    except (RuntimeError, OSError) as error:
        print(f"house-style: could not run: {error}")
        return 2
    for line in found:
        print(line)
    print(f"house-style: {len(found)} finding(s)" if found else "house-style: clean")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
