#!/usr/bin/env python3
"""Check the format of a job's spec and design, so that no agent has to judge it by reading.

  spec-lint.py <job_dir>

Reads <job_dir>/spec.md and, when it exists, <job_dir>/design.md. A short job has no design: its
slices are in the spec. It checks only what the text shows; whether the content is right is the
design review's question and the human's.

  - the spec has an `AC-n` line, each number once, each with a Given, a When and a Then
  - every AC-n has a slice, and every AC-n the spec or the design names has its line in the spec
  - every slice names an AC-n and has an `Automated:` line and a `Manual:` line
  - no slice follows a ONE-WAY slice of the same ticket unless it is one-way too
  - every item under `## Defaults` is marked `from <source>` or `assumed`
  - with a design: every ticket has an `after:` line, and the design has a `Rejected shape:` line per ticket
  - the spec has a `## Goal` and a `## Seams` with text; a design has a `## File tree` with text
  - every ONE-WAY mark names its Decision (`spec-N`), and that Decision is under the spec's `## Decisions`
  - the spec holds no file path and no code block (a block with no language counts when a line reads as
    code), outside `## Defaults` (a source may be a file)
    and a short job's `## Slices`

Prints `LINT: PASS`, or `LINT: FAIL` and one `- <file>: <problem>. <fix>` line per problem.
Exit 0 pass, 1 fail, 2 a usage error or a missing spec.
"""
import os
import re
import sys

SPEC, DESIGN = "spec.md", "design.md"
FENCE = re.compile(r"^\s*(```|~~~)\s*([\w+-]*)")
PROSE_FENCES = {"", "text", "plain", "gherkin", "markdown", "md"}
AC_LINE = re.compile(r"^AC-(\d+)\b")
AC_LOOSE = re.compile(r"^\W+AC-(\d+)\b")
AC_NAMED = re.compile(r"\bAC-(\d+)\b")
SLICE_START = re.compile(r"^[\s#>*\-]*Slice\s+(\d+)\b", re.IGNORECASE)
TICKET_START = re.compile(r"^[\s#>*\-`]*t(\d+)\b")
ITEM_START = re.compile(r"^\s*(?:[-*]|\d+\.)\s+")
ONE_WAY = re.compile(r"\bONE-WAY\b(?!:\s*(?:none|no|n/a)\b)", re.IGNORECASE)
CODE_LINE = re.compile(r"[;{}]\s*$|^\s*(import|package|class|def|function|public|private|const|let|var|return)\b|=>|\)\s*\{")
PATH = re.compile(r"(?<![\w/:.+-])(?!(?:application|audio|font|image|message|model|multipart|text|video)/)(?:[\w.-]+/)+[\w-][\w.-]*\.[A-Za-z]{1,5}\b(?![+\w])")


def sections(text):
    """Map each `## ` heading, lower-cased, to its lines. A heading that repeats keeps every part, in order."""
    out, name, fenced = {}, None, False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            name = line[3:].strip().lower()
            out.setdefault(name, [])
            continue
        if name is not None:
            out[name].append(line)
    return out


def section(parts, prefix):
    for name, lines in parts.items():
        if name.startswith(prefix):
            return lines
    return None


def blocks(lines, start):
    """Split lines into (number, lines) blocks, each from a line `start` matches to the next such line."""
    out = []
    for line in lines:
        found = start.match(line)
        if found:
            out.append((int(found.group(1)), [line]))
        elif out:
            out[-1][1].append(line)
    return out


def has_line(lines, word):
    return any(re.match(rf"^\W*{word}\b", line, re.IGNORECASE) for line in lines)


def has_label(lines, label):
    return any(re.match(rf"^\W*{label}:\s*\S", line, re.IGNORECASE) for line in lines)


def lint_acs(spec_parts):
    """Return (defined AC numbers, problems)."""
    lines = section(spec_parts, "acceptance criteria")
    if lines is None:
        return set(), [f"{SPEC}: no `## Acceptance criteria` section. Add it with one `AC-n — should … when …` line per criterion"]
    problems = []
    for line in lines:
        loose = AC_LOOSE.match(line)
        if loose:
            problems.append(f"{SPEC}: AC-{loose.group(1)} does not start its line. Write `AC-{loose.group(1)} — should …` with nothing before it")
    found = blocks(lines, AC_LINE)
    if not found and not problems:
        problems.append(f"{SPEC}: no `AC-n` line under `## Acceptance criteria`. Write each criterion as `AC-n — should … when …`")
    seen = set()
    for number, body in found:
        if number in seen:
            problems.append(f"{SPEC}: AC-{number} is written twice. Give each criterion its own number")
        seen.add(number)
        for word in ("Given", "When", "Then"):
            if not has_line(body[1:], word):
                problems.append(f"{SPEC}: AC-{number} has no {word}. Add a `{word}` line under it")
    return seen, problems


def lint_slices(lines, where, defined):
    if lines is None:
        return [f"{where}: no `## Slices` section. Add it with one `Slice N` per vertical step"]
    found = blocks(lines, SLICE_START)
    if not found:
        return [f"{where}: no `Slice N` under `## Slices`. Start each slice with `Slice N: <title>`"]
    problems, delivered, previous, one_way_seen = [], set(), 0, False
    for number, body in found:
        if number <= previous:
            one_way_seen = False
        previous = number
        named = {int(n) for line in body for n in AC_NAMED.findall(line)}
        delivered |= named
        if not named:
            problems.append(f"{where}: Slice {number} names no AC-n. Add `Delivers: AC-n`")
        for label in ("Automated", "Manual"):
            if not has_label(body, label):
                fix = "the command and test filter that prove the slice" if label == "Automated" else "the step a person can try, or `Manual: none`"
                problems.append(f"{where}: Slice {number} has no `{label}:` line. Add `{label}:` with {fix}")
        one_way = any(ONE_WAY.search(line) for line in body)
        if one_way_seen and not one_way:
            problems.append(f"{where}: Slice {number} follows a ONE-WAY slice. Move every one-way slice after it")
        one_way_seen = one_way_seen or one_way
    for number in sorted(defined - delivered):
        problems.append(f"{where}: no slice delivers AC-{number}. Name it in a slice's `Delivers:` line")
    return problems


def lint_named(text, where, defined):
    named = {int(n) for n in AC_NAMED.findall(text)}
    return [f"{where}: names AC-{n}, which has no line under `## Acceptance criteria` in {SPEC}. Add the criterion or drop the name"
            for n in sorted(named - defined)]


def lint_defaults(spec_parts):
    lines = section(spec_parts, "defaults") or []
    items = []
    for line in lines:
        if ITEM_START.match(line):
            items.append(line.strip())
        elif items and line.strip():
            items[-1] += " " + line.strip()
    return [f"{SPEC}: a Default has no mark: \"{item[:70]}\". End it with `from <source>` or `assumed`"
            for item in items if not re.search(r"\bassumed\b|\bfrom\s+\S", item)]


def lint_tickets(spec_parts, design_text):
    lines = section(spec_parts, "tickets")
    if lines is None:
        return [f"{SPEC}: no `## Tickets` section. Add `t1` with its repo, its AC-n list and `after:`"]
    found = blocks(lines, TICKET_START)
    if not found:
        return [f"{SPEC}: no ticket under `## Tickets`. Start each ticket with `t1`, `t2` …"]
    problems = [f"{SPEC}: ticket t{number} has no `after:` line. Add `after: none` or the tickets that merge first"
                for number, body in found if not any(re.search(r"(?<![\w-])after:", line) for line in body)]
    shapes = len(re.findall(r"Rejected shape:", design_text))
    if shapes < len(found):
        problems.append(f"{DESIGN}: {shapes} `Rejected shape:` line(s) for {len(found)} ticket(s). Add one per ticket: the other design you weighed and why")
    return problems


def lint_no_code(spec_text, short):
    """The spec is behaviour only: file paths and code belong in the design."""
    problems, fenced, heading, untagged = [], False, "", False
    for n, line in enumerate(spec_text.splitlines(), 1):
        fence = FENCE.match(line)
        if fenced and untagged and not fence and CODE_LINE.search(line):
            problems.append(f"{SPEC}:{n}: a code block with no language. Move code to {DESIGN}")
            untagged = False
        if fence:
            untagged = not fenced and fence.group(2) == ""
            if not fenced and fence.group(2).lower() not in PROSE_FENCES:
                problems.append(f"{SPEC}:{n}: a `{fence.group(2)}` code block. Move code to {DESIGN}")
            fenced = not fenced
            continue
        if not fenced and line.startswith("## "):
            heading = line[3:].strip().lower()
        if heading.startswith("defaults") or (short and heading.startswith("slices")):
            continue
        path = PATH.search(line)
        if path:
            problems.append(f"{SPEC}:{n}: the file path `{path.group(0)}`. Move file paths to {DESIGN}")
    return problems


def filled(lines):
    return lines is not None and any(line.strip() for line in lines)


def lint_required(spec_parts, design_parts):
    """The sections a later step reads: the Goal, the Seams the builder tests at, the design's File tree."""
    problems = [f"{SPEC}: no `## {name}` section, or it is empty. {fix}" for name, fix in (
        ("Goal", "Write one sentence, from the user's side"),
        ("Seams", "Name the public boundaries the tests will use"),
    ) if not filled(section(spec_parts, name.lower()))]
    if design_parts is not None and not filled(section(design_parts, "file tree")):
        problems.append(f"{DESIGN}: no `## File tree` section, or it is empty. Add a `diff` tree of every file the tickets touch")
    return problems


def lint_one_way(spec_parts, texts):
    """Every ONE-WAY mark names its Decision, `spec-N`, and that Decision is under `## Decisions`."""
    decided = set(re.findall(r"\bspec-\d+\b", "\n".join(section(spec_parts, "decisions") or [])))
    problems = []
    for where, text in texts:
        for line in text.splitlines():
            if not ONE_WAY.search(line):
                continue
            named = set(re.findall(r"\bspec-\d+\b", line))
            if not named & decided:
                problems.append(f"{where}: a ONE-WAY mark names no Decision under `## Decisions`: \"{line.strip()[:70]}\". "
                                "End it with its `spec-N` and add that Decision to the spec")
    return problems


def lint(job_dir):
    spec_text = open(os.path.join(job_dir, SPEC)).read()
    design_path = os.path.join(job_dir, DESIGN)
    design_text = open(design_path).read() if os.path.exists(design_path) else None
    short = design_text is None
    spec_parts = sections(spec_text)
    defined, problems = lint_acs(spec_parts)
    if short:
        problems += lint_slices(section(spec_parts, "slices"), SPEC, defined)
    else:
        problems += lint_slices(section(sections(design_text), "slices"), DESIGN, defined)
        problems += lint_named(design_text, DESIGN, defined)
        problems += lint_tickets(spec_parts, design_text)
    problems += lint_named(spec_text, SPEC, defined)
    problems += lint_defaults(spec_parts)
    problems += lint_no_code(spec_text, short)
    problems += lint_required(spec_parts, None if short else sections(design_text))
    one_way_texts = [(SPEC, "\n".join(section(spec_parts, "slices") or []))] if short else [(DESIGN, design_text)]
    problems += lint_one_way(spec_parts, one_way_texts)
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    if not os.path.exists(os.path.join(argv[1], SPEC)):
        print(f"spec-lint: no {SPEC} in {argv[1]}; write the spec first", file=sys.stderr)
        return 2
    problems = lint(argv[1])
    if not problems:
        print("LINT: PASS")
        return 0
    print("LINT: FAIL")
    for problem in problems:
        print(f"- {problem}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
