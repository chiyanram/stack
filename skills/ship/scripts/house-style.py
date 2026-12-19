#!/usr/bin/env python3
"""Fail when a branch adds code that breaks a house rule a check can see, in any repo.

  house-style.py --repo WORKTREE --base REF

Reads the lines `git diff BASE...HEAD` adds and reports each one that breaks a rule below. A repo with
java-guardrails also has some of these as build checks; this one runs in every Ship job, with or without them.

  test source   a JUnit or Hamcrest assertion (import or call)          → AssertJ: assertThat(...), assertThatThrownBy(...)
  Java/Kotlin   JSON in a one-line string with escaped quotes            → a text block, formatted as JSON
  Gradle build  a new Groovy build file (*.gradle)                       → build.gradle.kts / settings.gradle.kts
                a version in a build file ("g:a:1.0", id(...) version)   → gradle/libs.versions.toml (settings files exempt)
                apply(plugin = ...), apply plugin:, classpath(...)      → plugins { alias(libs.plugins....) }
                an eager task API (create, getByName, all, withType {}) → register, named, configureEach
                afterEvaluate                                            → lazy properties, pluginManager.withPlugin
                sourceCompatibility / targetCompatibility               → java { toolchain { languageVersion = ... } }
  catalog       an alias with an underscore in gradle/*.versions.toml    → dashes
  wrapper       an -all distribution, or no distributionSha256Sum        → -bin and the published SHA-256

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
GRADLE = (".gradle", ".gradle.kts")
SETTINGS = re.compile(r"(^|/)settings\.gradle(\.kts)?$")
CATALOG = re.compile(r"(^|/)gradle/[^/]+\.versions\.toml$")
WRAPPER = re.compile(r"(^|/)gradle/wrapper/gradle-wrapper\.properties$")
CATALOG_FIX = "declare it in gradle/libs.versions.toml and use libs.<alias> or alias(libs.plugins.<alias>)"
LAZY = "configureEach { } on the lazy collection: tasks.withType<T>().configureEach { }, tasks.named(\"x\") { }"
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
    ("project build", re.compile(r"[\"'][\w.-]+:[\w.-]+:\d[^\"'\s]*[\"']"), "version literal in a build file", CATALOG_FIX),
    ("project build", re.compile(r"\bid\s*\(?\s*[\"'][\w.-]+[\"']\s*\)?\s+version\b"), "plugin version in a build file", CATALOG_FIX),
    (
        "build",
        re.compile(r"\bapply\s*\(\s*plugin\b|\bapply\s+plugin\s*:|\bclasspath\s*\(\s*([\"']|libs\.)|\bclasspath\s+[\"']"),
        "plugin applied outside the plugins block",
        "apply it in plugins { alias(libs.plugins.<alias>) }",
    ),
    (
        "build",
        re.compile(r"\btasks\.(create|getByName|getByPath|findByName|findByPath|replace)\s*[(<]|\bby\s+tasks\.(creating|getting)\b"),
        "eager task API",
        "tasks.register(...) to add a task, tasks.named(...) to configure one, by tasks.registering / by tasks.existing",
    ),
    ("build", re.compile(r"\b(whenTaskAdded|whenObjectAdded)\b|\btasks\.all\s*[({]"), "eager task API", LAZY),
    ("build", re.compile(r"\.withType\s*(<[^>]+>\s*(\(\s*\))?|\([^)]*\))\s*\{"), "eager task API: withType { }", LAZY),
    ("build", re.compile(r"^\s*task\s+\w+\s*[({]"), "eager task API: task x { }", "tasks.register(\"x\") { }"),
    (
        "build",
        re.compile(r"\bafterEvaluate\b"),
        "afterEvaluate in a build file",
        "use lazy properties (Property, Provider) and pluginManager.withPlugin(...) instead",
    ),
    (
        "build",
        re.compile(r"\b(source|target)Compatibility\b"),
        "Java version set by source/targetCompatibility",
        "java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }",
    ),
    ("catalog", re.compile(r"^\s*[\w.-]*_[\w.-]*\s*="), "underscore in a version catalog alias", "use dashes: group-artifact"),
    ("wrapper", re.compile(r"^\s*distributionUrl\s*=.*-all\.zip"), "-all Gradle distribution", "point distributionUrl at gradle-<version>-bin.zip"),
)
SCOPES = {
    "code": lambda path: path.endswith(CODE),
    "test": lambda path: path.endswith(CODE) and bool(TEST_DIRS.search(path)),
    "build": lambda path: path.endswith(GRADLE),
    "project build": lambda path: path.endswith(GRADLE) and not SETTINGS.search(path),
    "catalog": lambda path: bool(CATALOG.search(path)),
    "wrapper": lambda path: bool(WRAPPER.search(path)),
}
COMMENTS = ("//", "*", "/*", "#")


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


def git(repo, *args):
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout


def findings(lines):
    for path, number, text in lines:
        if text.lstrip().startswith(COMMENTS):
            continue
        for scope, pattern, what, fix in RULES:
            if SCOPES[scope](path) and pattern.search(text):
                yield f"{path}:{number}: {what} — {fix}"


def file_findings(repo, base):
    """Rules on whole files: a Groovy build file the branch adds, a wrapper it changes without a checksum."""
    for status, path in (line.split("\t", 1) for line in git(repo, "diff", "--name-status", "--no-renames", f"{base}...HEAD").splitlines()):
        if status == "A" and path.endswith(".gradle"):
            yield f"{path}:1: Groovy build file added — write it in the Kotlin DSL: {path}.kts"
        if status in ("A", "M") and WRAPPER.search(path) and "distributionSha256Sum" not in git(repo, "show", f"HEAD:{path}"):
            yield (
                f"{path}:1: wrapper without distributionSha256Sum — set it to the SHA-256 published for that distribution "
                "(https://gradle.org/release-checksums/)"
            )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--base", required=True)
    args = parser.parse_args(argv)
    try:
        found = list(findings(added_lines(args.repo, args.base))) + list(file_findings(args.repo, args.base))
    except (RuntimeError, OSError) as error:
        print(f"house-style: could not run: {error}")
        return 2
    for line in found:
        print(line)
    print(f"house-style: {len(found)} finding(s)" if found else "house-style: clean")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
