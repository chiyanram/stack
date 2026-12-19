#!/usr/bin/env python3
"""Fail when a branch loosens a quality gate instead of fixing the code.

  gate-diff.py --repo WORKTREE --base REF

Reads `git diff BASE...HEAD` (committed changes since the merge base) and reports each loosened gate:

  added line     @SuppressWarnings, NOPMD, CHECKSTYLE:OFF / CHECKSTYLE.OFF, @SuppressFBWarnings, @Disabled,
                 assumeTrue / assumeFalse / assumeThat
  build file     maxWarnings or maxErrors raised, ignoreFailures = true, isIgnoreFailures = true, -Xlint:none,
                 -nowarn, Spotless ratchetFrom added, Error Prone check no longer an error or turned off,
                 -XepExcludedPaths, -XepDisableAllChecks, Error Prone disabled, PIT maxSurviving raised,
                 PIT exclusion added (excludedMethods, excludedClasses, excludedTestClasses, avoidCallsTo),
                 dependency-analysis severity warn or ignore, a dependency excluded, LockMode.STRICT removed,
                 -Werror removed, a JaCoCo coverage minimum lowered or removed, archives made non-reproducible
                 (preserveFileTimestamps true, reproducibleFileOrder false)
  settings file  FAIL_ON_PROJECT_REPOS or the STABLE_CONFIGURATION_CACHE preview removed
  gradle.properties  configuration cache turned off or its problems set to warn, warning mode no longer fail
  quality mode   quality.mode=warn (the java-guardrails switch that only reports)
  baseline       src/main/openapi/accepted-breaks.txt grew (an accepted breaking API change)
  gate config    any added line in a Checkstyle suppressions.xml; a new <exclude-pattern> or <exclude name>, or a
                 removed <rule ref>, in a PMD ruleset; a Checkstyle module removed, a suppression filter added,
                 a numeric property raised, a property removed or changed, a severity lowered
  baseline       added lines in src/test/resources/archunit_store/** or test-layout-baseline.txt
  build file     a task turned off (enabled = false), tests excluded from the run (excludeTestsMatching, an
                 exclude pattern naming Test or IT)
  test file      a deleted file under src/test/, or one renamed so that it is no longer a test source
  Ship's files   any change to a skill or agent file install.sh put in the repo (.agents/skills/<skill>/ with
                 install.sh's marker, or a .claude/agents or .github/agents file with sync.py's banner)

A baseline that shrinks, and a change that touches no gate, pass. Each finding is one line:
`file:line: <what loosened> — <how to fix>`, then a summary line. Comment lines added to *.java files are listed
after the findings for the code reviewer to judge; they never fail the run.

A loosened gate the human approved (a job that adopts a guardrail, an accepted API break) passes once it is
recorded: `--accept-into FILE` appends each current finding to FILE as `<file>: <what loosened>`, and is run as
a command of its own, on the human's yes, so that the host can ask them. `--accepted FILE` then lists those
findings as accepted instead of failing on them. A missing FILE accepts nothing.

Exit 0 when nothing loosened (or each finding is accepted, or --accept-into recorded them), 1 when something
did, 2 when git or the arguments fail (never clean on error).
"""
import argparse
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

LINE_SUFFIXES = (".java", ".kt", ".kts", ".groovy", ".gradle", ".xml", ".yml", ".yaml", ".properties", ".toml")
CODE_SUFFIXES = (".java", ".kt", ".groovy")
FIX_SUPPRESS = "fix the code the check reports; a suppression needs a human-approved gate change"
FIX_BASELINE = "fix the new violation instead; a baseline only shrinks"
FIX_BUILD = "restore the gate setting and fix the code it reports"
LINE_RULES = (
    (CODE_SUFFIXES, re.compile(r"@SuppressWarnings\b"), "added @SuppressWarnings", FIX_SUPPRESS),
    (CODE_SUFFIXES, re.compile(r"@SuppressFBWarnings\b"), "added @SuppressFBWarnings", FIX_SUPPRESS),
    (LINE_SUFFIXES, re.compile(r"\bNOPMD\b"), "added NOPMD", FIX_SUPPRESS),
    (LINE_SUFFIXES, re.compile(r"CHECKSTYLE\s*[:.]\s*OFF", re.IGNORECASE), "added CHECKSTYLE:OFF", FIX_SUPPRESS),
    (CODE_SUFFIXES, re.compile(r"@Disabled\b"), "added @Disabled", "make the test pass, or delete it with the behaviour it covers"),
    (
        CODE_SUFFIXES,
        re.compile(r"\bassume(True|False|That)\s*\("),
        "added an assumption that can skip a test",
        "remove the assumption; a test runs every time",
    ),
    (LINE_SUFFIXES, re.compile(r"(is)?[iI]gnoreFailures\s*(=\s*true|\.set\(\s*true\s*\))"), "build ignores failures", FIX_BUILD),
    (LINE_SUFFIXES, re.compile(r"-Xlint:none\b|\"-nowarn\""), "javac warnings turned off", FIX_BUILD),
    (
        LINE_SUFFIXES,
        re.compile(r"\bquality\.mode\s*[=:]\s*warn\b"),
        "quality.mode=warn: the gate only reports",
        "keep quality.mode=error and fix the code; warn is for an old repo's adoption only",
    ),
    (LINE_SUFFIXES, re.compile(r"-XepExcludedPaths|-XepDisableAllChecks"), "Error Prone skips code", FIX_BUILD),
    (
        LINE_SUFFIXES,
        re.compile(r"errorprone\.(is)?[eE]nabled\s*(=\s*false|\.set\(\s*false\s*\))"),
        "Error Prone turned off",
        FIX_BUILD,
    ),
    (
        LINE_SUFFIXES,
        re.compile(r"\b(excludedMethods|excludedClasses|excludedTestClasses|avoidCallsTo)\b"),
        "PIT exclusion added",
        "kill the mutant with a test; an equivalent mutant needs the human's approval",
    ),
    (
        LINE_SUFFIXES,
        re.compile(r"\bseverity\s*\(\s*\"(warn|ignore)\"\s*\)"),
        "dependency-analysis issue no longer fails",
        "keep severity(\"fail\"); fix the dependency instead",
    ),
    (
        LINE_SUFFIXES,
        re.compile(r"\bexclude\s*\(\s*\"[^\":]+:[^\"]+\"\s*\)"),
        "dependency excluded from a check",
        "declare, scope or remove the dependency instead; an exclusion needs the human's approval",
    ),
    (
        (".gradle", ".kts"),
        re.compile(r"^(?!.*errorprone).*\b(is)?[eE]nabled\s*(=\s*false|\.set\(\s*false\s*\))"),
        "a task turned off",
        FIX_BUILD,
    ),
    (
        (".gradle", ".kts"),
        re.compile(r"\bexcludeTestsMatching\b|\bexclude\s*\(?\s*[\"'][^\"':]*(Test|IT)[^\"':]*[\"']"),
        "tests excluded from the run",
        "make the tests pass, or delete them with the behaviour they cover",
    ),
    (
        (".gradle", ".kts"),
        re.compile(r"\b(is)?[pP]reserveFileTimestamps\s*(=\s*true|\.set\(\s*true\s*\))|"
                   r"\b(is)?[rR]eproducibleFileOrder\s*(=\s*false|\.set\(\s*false\s*\))"),
        "archives no longer reproducible",
        "keep Gradle's defaults: preserveFileTimestamps = false, reproducibleFileOrder = true",
    ),
    (
        LINE_SUFFIXES,
        re.compile(r"\bratchetFrom\s*\("),
        "Spotless ratchetFrom added",
        "format the changed files instead; ratchetFrom is for adoption only",
    ),
)
SUPPRESSION_FILTERS = {
    "SuppressionCommentFilter",
    "SuppressWithNearbyCommentFilter",
    "SuppressWithPlainTextCommentFilter",
    "SuppressWarningsFilter",
    "SuppressWarningsHolder",
    "SuppressionXpathFilter",
    "SuppressionXpathSingleFilter",
    "SuppressionSingleFilter",
}
# The warn-mode block of java-guardrails calls remove("-Werror"): that one does not set it.
WERROR = re.compile(r"(?<!remove\()[\"']-Werror\b")
COMMENT = re.compile(r"^\s*(//|/\*|\*)")


class GitError(Exception):
    pass


class FileChange:
    def __init__(self, old_path, new_path):
        self.old_path = old_path
        self.new_path = new_path
        self.deleted = False
        self.added = []
        self.removed = []

    @property
    def path(self):
        return self.new_path or self.old_path


def git(repo, *args):
    try:
        result = subprocess.run(["git", "-c", "core.quotePath=false", "-C", repo, *args], capture_output=True, text=True)
    except OSError as error:
        raise GitError(f"cannot run git: {error}") from error
    if result.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {result.stderr.strip() or result.returncode}")
    return result.stdout


def show(repo, rev, path):
    """File text at a revision, or None when the file does not exist there."""
    if path is None:
        return None
    try:
        return git(repo, "show", f"{rev}:{path}")
    except GitError:
        return None


def strip_prefix(path):
    path = path.rstrip("\t")  # git ends a ---/+++ path that holds a space with a tab
    if path == "/dev/null":
        return None
    return path[2:] if path[:2] in ("a/", "b/") else path


def header(change, line):
    if line.startswith("deleted file mode"):
        change.deleted = True
    elif line.startswith("new file mode"):
        change.old_path = None
    elif line.startswith("--- "):
        change.old_path = strip_prefix(line[4:])
    elif line.startswith("+++ "):
        change.new_path = strip_prefix(line[4:])
    elif line.startswith("rename from "):
        change.old_path = line[len("rename from ") :]
    elif line.startswith("rename to "):
        change.new_path = line[len("rename to ") :]


def parse_diff(text):
    changes, current, in_hunk, old_line, new_line = [], None, False, 0, 0
    for line in text.splitlines():
        if line.startswith("diff --git "):
            paths = re.match(r"diff --git a/(.*) b/(.*)$", line)
            current = FileChange(*(paths.groups() if paths else (None, None)))
            changes.append(current)
            in_hunk = False
        elif current is None:
            continue
        elif line.startswith("@@"):
            match = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
            old_line, new_line, in_hunk = int(match.group(1)), int(match.group(2)), True
        elif not in_hunk:
            header(current, line)
        elif line.startswith("+"):
            current.added.append((new_line, line[1:]))
            new_line += 1
        elif line.startswith("-"):
            current.removed.append((old_line, line[1:]))
            old_line += 1
        elif line.startswith(" "):
            old_line, new_line = old_line + 1, new_line + 1
    return changes


def line_of(text, pattern, default=1):
    for number, line in enumerate((text or "").splitlines(), start=1):
        if re.search(pattern, line):
            return number
    return default


def is_build_file(path):
    return path.endswith(".gradle") or path.endswith(".gradle.kts")


def is_gradle_properties(path):
    return os.path.basename(path) == "gradle.properties"


def is_suppressions(path):
    return path.endswith("suppressions.xml") and "checkstyle" in path


def is_checkstyle_config(path):
    return path.endswith(".xml") and "checkstyle" in path and not is_suppressions(path)


def is_pmd_ruleset(path):
    return path.endswith(".xml") and "/pmd/" in f"/{path}"


def is_baseline(path):
    return (
        "src/test/resources/archunit_store/" in path
        or path.endswith("test-layout-baseline.txt")
        or path.endswith("accepted-breaks.txt")
    )


def is_test_source(path):
    return bool(path) and "src/test/" in path and path.endswith(CODE_SUFFIXES)


def line_findings(change):
    path = change.path
    for number, text in change.added:
        for suffixes, pattern, what, fix in LINE_RULES:
            if path.endswith(suffixes) and pattern.search(text):
                yield path, number, what, fix


def file_findings(change):
    path = change.path
    if change.deleted and is_test_source(change.old_path):
        yield change.old_path, 1, "deleted a test file", "keep the test; if its behaviour is gone, a human approves the deletion"
    elif is_test_source(change.old_path) and change.new_path and not is_test_source(change.new_path):
        yield change.new_path, 1, f"test file {change.old_path} renamed so it no longer runs", (
            "keep the test where the build runs it; if its behaviour is gone, a human approves the deletion"
        )
    if is_baseline(path):
        for number, text in change.added:
            if text.strip():
                yield path, number, "baseline grew", FIX_BASELINE
    if is_suppressions(path):
        for number, text in change.added:
            if text.strip():
                yield path, number, "Checkstyle suppression added", FIX_BASELINE
    if is_pmd_ruleset(path):
        yield from pmd_findings(change)


def pmd_findings(change):
    path = change.path
    for number, text in change.added:
        if "<exclude-pattern>" in text:
            yield path, number, "PMD exclude-pattern added", FIX_BASELINE
        if re.search(r"<exclude\s+name=", text):
            yield path, number, "PMD rule excluded", FIX_BUILD
    added_refs = {m for _, text in change.added for m in re.findall(r'<rule\s+ref="([^"]+)"', text)}
    for number, text in change.removed:
        for ref in re.findall(r'<rule\s+ref="([^"]+)"', text):
            if ref not in added_refs:
                yield path, number, f"PMD rule {ref} removed (base line {number})", FIX_BUILD


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def checkstyle_modules(text):
    """{module key: {property: value}}; the key is the module path plus its index among same-named siblings."""
    root = ET.fromstring(text)
    modules = {}

    def walk(element, prefix):
        seen = {}
        for child in element.findall("module"):
            name = child.get("name", "")
            seen[name] = seen.get(name, 0) + 1
            key = f"{prefix}/{name}#{seen[name]}"
            modules[key] = {p.get("name"): p.get("value") for p in child.findall("property")}
            walk(child, key)

    modules[f"/{root.get('name', '')}"] = {p.get("name"): p.get("value") for p in root.findall("property")}
    walk(root, f"/{root.get('name', '')}")
    return modules


def short(key):
    return key.rsplit("/", 1)[-1].split("#")[0]


def checkstyle_findings(path, base_text, head_text):
    try:
        base = checkstyle_modules(base_text) if base_text else {}
        head = checkstyle_modules(head_text)
    except ET.ParseError as error:
        yield path, 1, f"Checkstyle config does not parse ({error})", "fix the XML"
        return
    for key in base.keys() - head.keys():
        name = short(key)
        yield path, line_of(base_text, rf'name="{name}"'), f"Checkstyle module {name} removed", FIX_BUILD
    for key in head.keys() - base.keys():
        name = short(key)
        if name in SUPPRESSION_FILTERS:
            yield path, line_of(head_text, rf'name="{name}"'), f"Checkstyle suppression filter {name} added", FIX_SUPPRESS
    for key in base.keys() & head.keys():
        yield from property_findings(path, short(key), base[key], head[key], head_text)


def property_findings(path, module, before, after, head_text):
    at = line_of(head_text, rf'name="{module}"')
    for name, old in before.items():
        new = after.get(name)
        if new is None:
            yield path, at, f"Checkstyle {module} property {name} removed", FIX_BUILD
        elif name == "severity" and old != new:
            yield path, at, f"Checkstyle {module} severity {old} → {new}", FIX_BUILD
        elif number(old) is not None and number(new) is not None:
            if number(new) > number(old):
                yield path, at, f"Checkstyle {module} {name} raised {old} → {new}", FIX_BUILD
        elif old != new:
            yield path, at, f"Checkstyle {module} {name} changed {old} → {new}", "keep the old value, or get a human-approved gate change"


def limit(text, name):
    match = re.search(rf"\b{name}\s*(?:=|\.set\()\s*(\d+)", text or "")
    return int(match.group(1)) if match else None


def errorprone_levels(text):
    """{check name: level} from error("…")/warn("…")/disable("…") calls and -Xep:Name:LEVEL flags."""
    levels = {}
    for call, args in re.findall(r"\b(error|warn|disable)\s*\(((?:\s*\"[^\"]*\"\s*,?)+)\s*\)", text or ""):
        for name in re.findall(r"\"([A-Za-z0-9_]+)\"", args):
            levels[name] = {"error": "ERROR", "warn": "WARN", "disable": "OFF"}[call]
    for name, level in re.findall(r"-Xep:([A-Za-z0-9_]+)(?::(ERROR|WARN|OFF))?", text or ""):
        levels[name] = level or "ERROR"
    return levels


def coverage_minimums(text):
    """{counter: minimum} from the JaCoCo limits that name a counter, then a minimum."""
    return dict(re.findall(r"counter\s*=\s*[\"'](\w+)[\"']\s*;?\s*minimum\s*=\s*[\"']?([\d.]+)", text or ""))


def build_findings(path, base_text, head_text):
    for name in ("maxWarnings", "maxErrors", "maxSurviving"):
        old, new = limit(base_text, name), limit(head_text, name)
        if old is not None and (new is None or new > old):
            shown = "removed" if new is None else f"{old} → {new}"
            yield path, line_of(head_text, name, line_of(base_text, name)), f"{name} raised ({shown})", FIX_BUILD
    if "LockMode.STRICT" in (base_text or "") and "LockMode.STRICT" not in (head_text or ""):
        yield path, line_of(head_text, "dependencyLocking", line_of(base_text, "LockMode.STRICT")), (
            "strict dependency locking removed"
        ), FIX_BUILD
    for name, near, what in (
        ("FAIL_ON_PROJECT_REPOS", "repositoriesMode", "repositories no longer limited to settings"),
        ("STABLE_CONFIGURATION_CACHE", "enableFeaturePreview", "STABLE_CONFIGURATION_CACHE preview removed"),
    ):
        if name in (base_text or "") and name not in (head_text or ""):
            yield path, line_of(head_text, near, line_of(base_text, name)), what, FIX_BUILD
    if WERROR.search(base_text or "") and not WERROR.search(head_text or ""):
        yield path, line_of(base_text, WERROR.pattern), "-Werror removed", FIX_BUILD
    minimums = coverage_minimums(head_text)
    for counter, old in coverage_minimums(base_text).items():
        new = minimums.get(counter)
        if new is None or number(new) < number(old):
            shown = "removed" if new is None else f"lowered ({old} → {new})"
            yield path, line_of(head_text, rf"counter.*{counter}"), f"coverage minimum {counter} {shown}", FIX_BUILD
    before, after = errorprone_levels(base_text), errorprone_levels(head_text)
    for name, old in sorted(before.items()):
        new = after.get(name)
        if old == "ERROR" and new != "ERROR":
            yield path, line_of(head_text, rf"\b{name}\b", line_of(base_text, rf"\b{name}\b")), (
                f"Error Prone {name} no longer an error ({new or 'removed'})"
            ), FIX_BUILD
    for name, new in sorted(after.items()):
        if new == "OFF" and before.get(name) != "OFF":
            yield path, line_of(head_text, rf"\b{name}\b"), f"Error Prone {name} turned off", FIX_BUILD


def gradle_property(text, key):
    match = re.search(rf"^\s*{re.escape(key)}\s*[=:]\s*(\S*)", text or "", re.MULTILINE)
    return match[1].lower() if match else None


def properties_findings(path, base_text, head_text):
    """Gradle's own gates in gradle.properties: the configuration cache and the warning mode."""
    cache = "org.gradle.configuration-cache"
    if gradle_property(base_text, cache) == "true" and gradle_property(head_text, cache) != "true":
        yield path, line_of(head_text, re.escape(cache), line_of(base_text, re.escape(cache))), "configuration cache turned off", FIX_BUILD
    problems = f"{cache}.problems"
    if gradle_property(head_text, problems) == "warn" and gradle_property(base_text, problems) != "warn":
        yield path, line_of(head_text, re.escape(problems)), "configuration cache problems only warn", FIX_BUILD
    mode = "org.gradle.warning.mode"
    if gradle_property(base_text, mode) == "fail" and gradle_property(head_text, mode) != "fail":
        yield path, line_of(head_text, re.escape(mode), line_of(base_text, re.escape(mode))), "Gradle deprecations no longer fail", (
            "keep org.gradle.warning.mode=fail and move off the deprecated API"
        )


def comment_lines(change):
    if not change.path.endswith(".java"):
        return []
    return [(change.path, number, text.strip()) for number, text in change.added if COMMENT.match(text) or "//" in code_part(text)]


def code_part(text):
    """The line with string literals blanked, so `"http://x"` is not taken for a comment."""
    return re.sub(r'"(?:\\.|[^"\\])*"', '""', text)


# What install.sh leaves in a repo it installed into: a marker in each skill folder, a banner in each agent file.
SHIP_MARKER = ".installed-by-factory-kit"
SHIP_BANNER = re.compile(r"Generated by (\.agents/)?scripts/sync\.py")
SHIP_SKILL = re.compile(r"^((?:\.agents|\.claude)/skills/[^/]+)/")
FIX_SHIP = "revert it; a ticket never edits the installed Ship kit (change the kit in its own repo, then reinstall)"


def ship_file_findings(repo, rev, change):
    """A change to a file install.sh wrote: the kit's text steers every later job, so a ticket must not edit it."""
    for path in {change.old_path, change.new_path} - {None}:
        skill = SHIP_SKILL.match(path)
        if skill and show(repo, rev, f"{skill[1]}/{SHIP_MARKER}") is not None:
            return [(change.path, 1, "changed an installed Ship skill", FIX_SHIP)]
        if path.startswith((".claude/agents/", ".github/agents/")) and SHIP_BANNER.search(show(repo, rev, path) or ""):
            return [(change.path, 1, "changed an installed Ship agent", FIX_SHIP)]
    return []


def analyse(repo, base):
    git(repo, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
    merge_base = git(repo, "merge-base", base, "HEAD").strip()
    diff = git(repo, "diff", "--no-color", "--no-ext-diff", "-U0", "-M", f"{merge_base}..HEAD")
    findings, comments = [], []
    for change in parse_diff(diff):
        findings.extend(line_findings(change))
        findings.extend(file_findings(change))
        findings.extend(ship_file_findings(repo, merge_base, change))
        comments.extend(comment_lines(change))
        checks = (
            (is_build_file, build_findings),
            (is_checkstyle_config, checkstyle_findings),
            (is_gradle_properties, properties_findings),
        )
        for matches, check in checks:
            if change.new_path and matches(change.new_path):
                base_text = show(repo, merge_base, change.old_path)
                head_text = show(repo, "HEAD", change.new_path)
                findings.extend(check(change.new_path, base_text, head_text or ""))
    reported = {(path, line) for path, line, _, _ in findings}
    return findings, [c for c in comments if (c[0], c[1]) not in reported]


def accepted_key(path, what):
    """A finding as the human accepts it: no line number, which moves with later edits."""
    return f"{path}: {what}"


def read_accepted(path):
    if not path or not os.path.exists(path):
        return set()
    with open(path) as f:
        return {line.strip() for line in f if line.strip() and not line.startswith("#")}


def render(findings, comments, base, accepted=()):
    out = [f"{path}:{line}: {what} — {fix}" for path, line, what, fix in findings]
    if accepted:
        out.append("")
        out.append("Loosened gates the human accepted (not failing):")
        out.extend(f"{path}:{line}: {what}" for path, line, what, _ in accepted)
    if comments:
        out.append("")
        out.append("New comment lines in *.java, for the code reviewer to judge (not failing):")
        out.extend(f"{path}:{line}: {text}" for path, line, text in comments)
    verdict = "FAIL" if findings else "PASS"
    out.append(f"gate-diff {verdict}: {len(findings)} loosened gate(s), {len(comments)} new comment line(s) since {base}")
    return "\n".join(out) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fail when a branch loosens a quality gate.")
    parser.add_argument("--repo", required=True, help="repository or worktree")
    parser.add_argument("--base", required=True, help="base ref, for example origin/main")
    record = parser.add_mutually_exclusive_group()
    record.add_argument("--accepted", help="the file of findings the human accepted; they do not fail")
    record.add_argument("--accept-into", help="record every current finding in this file as accepted by the human")
    args = parser.parse_args(argv)
    try:
        findings, comments = analyse(args.repo, args.base)
    except GitError as error:
        print(f"gate-diff.py: {error}", file=sys.stderr)
        return 2
    if args.accept_into:
        known = read_accepted(args.accept_into)
        new = [accepted_key(path, what) for path, _, what, _ in findings if accepted_key(path, what) not in known]
        with open(args.accept_into, "a") as f:
            f.writelines(f"{key}\n" for key in dict.fromkeys(new))
        print(f"gate-diff: recorded {len(new)} accepted finding(s) in {args.accept_into}")
        return 0
    allowed = read_accepted(args.accepted)
    accepted = [f for f in findings if accepted_key(f[0], f[2]) in allowed]
    findings = [f for f in findings if accepted_key(f[0], f[2]) not in allowed]
    sys.stdout.write(render(findings, comments, args.base, accepted))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
