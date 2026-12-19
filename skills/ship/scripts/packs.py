#!/usr/bin/env python3
"""Select the stack-pack rules that apply to one change, so agents read only those.

  packs.py --profile PROFILE (--files PATH ... | --files-from FILE | --all)
           [--lens code|security|observability|all] [--stack "tool=value, ..."]
           [--code DIR] [--text FILE ...] [--out FILE]
  packs.py --check         parse every pack and standard; print `PACKS: OK`, or exit 2 with the line to fix

  --files / --files-from   changed paths, relative to the repo root (--files-from - reads stdin)
  --all                    every pack, whatever the files (the spec side, before a design exists)
  --profile                the repo profile; its `stack:` line gives the versions
  --lens                   keep only rules with this lens (default: all)
  --stack                  versions decided in the job, over the profile's (a new repo has no build file yet)
  --code                   the repo or worktree the paths are in: a section with a `Load when code has:` line is
                           kept only when one of its strings is in a listed file there or in a --text file
  --text                   more text to search for those strings, such as the ticket's design.md
  --out                    a rules.md or rules-<name>.md inside a .ship folder; no other file is written

A rule applies when its pack's `Load when:` globs match a file, its `[lens: …]` is the lens asked for,
and every condition in its `[applies: …]`, and in its pack's `Applies:` line when the pack has one, holds for
the profile's `stack:` line. A condition on a tool
the profile marks `unknown` skips the rule and is counted in a Note. Rules under `## Taste` or
`## Not yet verified` are listed separately, as Notes only. A rule tagged `[enforced: tool:check]` is left out when
the profile's `guardrails:` line names that tool: the build enforces it, so no agent reads it.
A `## ` section whose next line is `Load when code has: `s1`, `s2`` holds only when --code is given and one of
those strings is in the code or text searched; without --code, and with --all, every section holds.
The tags pick the rules and are not printed; only a Note keeps them, because it can send the reader to its source.

A native rule file starts with a YAML header instead: `paths:` (the globs; Claude Code loads the file natively by
them, Copilot by the same list in `applyTo:`) and, optionally, `ship-code-has:` (the strings that hold the whole file
back, as `Load when code has:` does). Its rules carry no tags: `## Security` and `## Observability` hold those
lenses' rules, every other heading is the code lens, and sources live in rules/SOURCES.md.

It reads the kit's rule packs and, when the folder exists, the human's company standards in
~/.ship/standards/*.md: the same format, kept outside every repo. A rule there needs no `[source: …]`.

Exit 0 on success, 2 on a usage or parse error.
"""
import argparse
import os
import re
import sys

STACK_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules")
STANDARDS_DIR = os.path.join(os.path.expanduser("~"), ".ship", "standards")
LENSES = ("code", "security", "observability")
TOOLS = ("java", "micronaut", "micronaut-test", "junit", "testcontainers", "azurerm", "plan", "telemetry", "metrics-api")
NOTE_SECTIONS = ("Taste", "Not yet verified")
GUARDRAILS = ("spotless", "checkstyle", "pmd", "archunit", "errorprone", "nullaway", "testlayout", "pitest", "locking", "dependency-analysis", "oasdiff", "openapi", "golden")
HEADER_KEYS = ("paths", "applyTo", "ship-code-has")
NOT_PACKS = ("index.md", "SOURCES.md")
TAG = re.compile(r" ?\[(?:lens|applies|enforced|source): [^\]]*\]")
CONDITION = re.compile(r"^(?P<tool>[a-z-]+)\s*(?P<op>>=|<|=)\s*(?P<value>[\w.|-]+)$")


class PackError(Exception):
    pass


def read(path):
    with open(path) as f:
        return f.read()


def glob_to_regex(glob):
    """`**/` spans directories, `*` stays inside one, `?` is one character."""
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif glob.startswith("**", i):
            out, i = out + ".*", i + 2
        elif glob[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif glob[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile("^" + out + "$")


def parse_conditions(text, where):
    conditions = []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        match = CONDITION.match(part)
        if not match or match["tool"] not in TOOLS:
            raise PackError(f"{where}: cannot read applies condition {part!r}")
        conditions.append((match["tool"], match["op"], match["value"]))
    return conditions


def parse_header(text, where):
    """The YAML header of a native rule file: `key: "a,b"` or `key:` then `  - "item"` lines, as {key: [items]}."""
    header, key = {}, None
    for number, line in enumerate(text.splitlines(), 2):
        if not line.strip():
            continue
        item = re.match(r'^\s+-\s+"?([^"]*)"?\s*$', line)
        pair = re.match(r'^([\w-]+):\s*(.*)$', line)
        if item and key:
            header[key].append(item[1])
        elif pair:
            key, value = pair[1], pair[2].strip().strip('"')
            header[key] = [v.strip() for v in value.split(",") if v.strip()]
        else:
            raise PackError(f"{where}:{number}: cannot read header line {line!r}")
    return header


def parse_native(name, text):
    """A native rule file: a `paths:` header that Claude Code reads (`applyTo:` for Copilot), rules as plain bullets.
    `## Security` and `## Observability` hold those lenses' rules; every other heading is the code lens.
    An optional `ship-code-has:` header holds the whole file back unless the code has one of its strings."""
    head, _, body = text[4:].partition("\n---\n")
    header = parse_header(head, f"{name}.md")
    if not header.get("paths"):
        raise PackError(f"{name}.md: the header has no paths: list")
    unknown = set(header) - set(HEADER_KEYS)
    if unknown:
        raise PackError(f"{name}.md: unknown header key {sorted(unknown)[0]!r}; use {', '.join(HEADER_KEYS)}")
    offset = text[:len(text) - len(body)].count("\n")
    rules, h2, h3 = [], "", ""
    for number, line in enumerate(body.splitlines(), offset + 1):
        if line.startswith("## "):
            h2, h3 = line[3:].strip(), ""
        elif line.startswith("### "):
            h3 = line[4:].strip()
        elif line.startswith("- "):
            if TAG.search(line):
                raise PackError(f"{name}.md:{number}: a native rule file has no [lens/applies/enforced/source] tags; "
                                "put the rule under ## Security or ## Observability for its lens, and its source in SOURCES.md")
            rules.append({
                "text": line,
                "lens": h2.lower() if h2 in ("Security", "Observability") else "code",
                "conditions": [],
                "section": h2 + (f" / {h3}" if h3 else ""),
                "note": h2 in NOTE_SECTIONS,
                "enforced": None,
                "needs": header.get("ship-code-has", []),
            })
    return name, [glob_to_regex(g) for g in header["paths"]], rules


def parse_pack(path):
    """Return (name, globs, rules); each rule is a dict with text, lens, conditions, section, note."""
    name = os.path.basename(path)[:-3]
    text = read(path)
    if text.startswith("---\n"):
        return parse_native(name, text)
    lines = text.splitlines()
    load = next((line for line in lines[:4] if line.startswith("Load when: ")), None)
    if load is None:
        raise PackError(f"{name}: no 'Load when:' line under the title")
    globs = [glob_to_regex(g) for g in re.findall(r"`([^`]+)`", load)]
    whole = next((line for line in lines[:6] if line.startswith("Applies: ")), None)
    pack_conditions = parse_conditions(",".join(re.findall(r"`([^`]+)`", whole)), name) if whole else []
    rules, h2, h3, needs = [], "", "", []
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            h2, h3, needs = line[3:].strip(), "", []
        elif line.startswith("Load when code has: "):
            needs = re.findall(r"`([^`]+)`", line)
            if not h2 or not needs:
                raise PackError(f"{name}.md:{number}: 'Load when code has:' belongs under a ## heading, with strings in backticks")
        elif line.startswith("### "):
            h3 = line[4:].strip()
        elif line.startswith("- "):
            where = f"{name}.md:{number}"
            lens = re.search(r"\[lens: (code|security|observability)\]", line)
            if not lens:
                raise PackError(f"{where}: rule has no [lens: …] tag")
            applies = re.search(r"\[applies: ([^\]]+)\]", line)
            enforced = re.search(r"\[enforced: ([a-z-]+):[^\]]+\]", line)
            if enforced and enforced[1] not in GUARDRAILS:
                raise PackError(f"{where}: unknown guardrail tool {enforced[1]!r}")
            rules.append({
                "text": line,
                "lens": lens[1],
                "conditions": pack_conditions + (parse_conditions(applies[1], where) if applies else []),
                "section": h2 + (f" / {h3}" if h3 else ""),
                "note": h2 in NOTE_SECTIONS,
                "enforced": enforced[1] if enforced else None,
                "needs": needs,
            })
    return name, globs, rules


def load_packs(stack_dir=STACK_DIR, standards_dir=None):
    packs = []
    for f in sorted(os.listdir(stack_dir)):
        if f.endswith(".md") and f not in NOT_PACKS:
            packs.append(parse_pack(os.path.join(stack_dir, f)))
    if standards_dir and os.path.isdir(standards_dir):
        for f in sorted(os.listdir(standards_dir)):
            if f.endswith(".md"):
                try:
                    name, globs, rules = parse_pack(os.path.join(standards_dir, f))
                except PackError as error:
                    raise PackError(f"{standards_dir}: {error}") from error
                packs.append((f"standards/{name}", globs, rules))
    return packs


def parse_stack(text):
    """`java=25, micronaut=5.2.9` as {tool: value}."""
    stack = {}
    for part in text.split(","):
        if "=" in part:
            tool, value = part.split("=", 1)
            stack[tool.strip()] = value.strip()
    return stack


def read_guardrails(profile_path):
    """The tools the profile's `guardrails:` line names."""
    for line in read(profile_path).splitlines():
        line = line.strip().lstrip("-").strip()
        if line.startswith("guardrails:"):
            return {t.strip() for t in line[len("guardrails:"):].split(",") if t.strip() in GUARDRAILS}
    return set()


def read_stack(profile_path):
    """The profile's `stack:` line as {tool: value}; None when the profile has no such line."""
    for line in read(profile_path).splitlines():
        line = line.strip().lstrip("-").strip()
        if line.startswith("stack:"):
            return parse_stack(line[len("stack:"):])
    return None


def version(value):
    parts = re.findall(r"\d+", value)
    return tuple(int(p) for p in parts) if parts else None


def same(have, wanted):
    """`plan=flex` compares words; `junit=5` matches 5.14.5 by its leading parts."""
    have_v, want_v = version(have), version(wanted)
    if have_v is None or want_v is None:
        return have == wanted
    return have_v[:len(want_v)] == want_v


def holds(condition, stack):
    """True, False, or 'unknown' for one condition against the stack line."""
    tool, op, wanted = condition
    have = stack.get(tool)
    if have is None:
        return False
    if have == "unknown":
        return "unknown"
    if op == "=":
        return any(same(have, option) for option in wanted.split("|"))
    have_v, want_v = version(have), version(wanted)
    if have_v is None or want_v is None:
        raise PackError(f"cannot compare {tool} {have!r} with {wanted!r}")
    width = max(len(have_v), len(want_v))
    have_v, want_v = have_v + (0,) * (width - len(have_v)), want_v + (0,) * (width - len(want_v))
    return have_v >= want_v if op == ">=" else have_v < want_v


def read_code(root, files, texts=()):
    """The text of each listed file that exists under root, then each extra text file; unreadable files are skipped."""
    parts = []
    for path in [os.path.join(root, f) for f in files] + list(texts):
        try:
            with open(path, errors="replace") as f:
                parts.append(f.read())
        except OSError:
            continue
    return "\n".join(parts)


def select(packs, files, stack, lens, every, guardrails=frozenset(), code=None):
    """`code` is the text --code and --text found, or None to keep every section."""
    chosen, rules, notes, unknown, built, skipped = [], [], [], {}, 0, []
    for name, globs, pack_rules in packs:
        if not every and not any(g.match(f) for f in files for g in globs):
            continue
        chosen.append(name)
        for rule in pack_rules:
            if lens != "all" and rule["lens"] != lens:
                continue
            if rule["enforced"] in guardrails:
                built += 1
                continue
            if rule["needs"] and code is not None and not every and not any(n in code for n in rule["needs"]):
                where = f"{name}: {rule['section']}"
                if where not in skipped:
                    skipped.append(where)
                continue
            results = [holds(c, stack) for c in rule["conditions"]]
            if False in results:
                continue
            if "unknown" in results:
                for tool in sorted({c[0] for c, r in zip(rule["conditions"], results) if r == "unknown"}):
                    unknown[tool] = unknown.get(tool, 0) + 1
                continue
            (notes if rule["note"] else rules).append((name, rule))
    return chosen, rules, notes, unknown, built, skipped


def render(chosen, rules, notes, unknown, built, skipped, lens, stack_missing):
    out = [f"# Stack rules: lens {lens}", ""]
    if not chosen:
        return "\n".join(out + ["No rule pack applies to these files.", ""])
    out += [f"Packs: {', '.join(chosen)}. Generated by scripts/packs.py from the changed files and the profile's `stack:` line. Apply these rules; do not open the packs.", ""]
    if stack_missing:
        out += ["Note: the profile has no `stack:` line, so every version-tagged rule was skipped. Run /ship profile again.", ""]
    if built:
        out += [f"Note: {built} rules are enforced by this repo's build checks and are not listed.", ""]
    if skipped:
        out += [f"Note: no listed code or design uses these sections, so they are left out: {'; '.join(skipped)}. Each review round selects them again from the code at HEAD.", ""]
    for tool, count in sorted(unknown.items()):
        out += [f"Note: version unknown: {count} {tool} rules skipped.", ""]
    section = None
    for name, rule in rules:
        heading = f"## {name}: {rule['section']}"
        if heading != section:
            out += ["", heading, ""] if section else [heading, ""]
            section = heading
        out.append(TAG.sub("", rule["text"]))
    if notes:
        out += ["", "## Notes only, never CHANGES", ""]
        out += [f"{rule['text']} ({name})" for name, rule in notes]
    return "\n".join(out) + "\n"


def main(argv=None, stack_dir=STACK_DIR, standards_dir=None):
    parser = argparse.ArgumentParser(description="Select the stack-pack rules for one change.")
    parser.add_argument("--profile")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--check", action="store_true")
    source.add_argument("--files", nargs="+")
    source.add_argument("--files-from")
    source.add_argument("--all", action="store_true")
    parser.add_argument("--lens", default="all", choices=LENSES + ("all",))
    parser.add_argument("--stack", default="")
    parser.add_argument("--code")
    parser.add_argument("--text", nargs="+", default=[])
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    args.stack_dir, args.standards_dir = stack_dir, STANDARDS_DIR if standards_dir is None else standards_dir
    if args.out and not (".ship" in os.path.abspath(args.out).split(os.sep) and re.fullmatch(r"rules(-[\w.-]+)?\.md", os.path.basename(args.out))):
        parser.error("--out writes only rules.md or rules-<name>.md inside a .ship folder")
    if not args.check and not args.profile:
        parser.error("--profile is required")
    try:
        if args.check:
            load_packs(args.stack_dir, args.standards_dir)
            print("PACKS: OK")
            return 0
        if args.files_from:
            text = sys.stdin.read() if args.files_from == "-" else read(args.files_from)
            files = [line.strip() for line in text.splitlines() if line.strip()]
        else:
            files = args.files or []
        stack = read_stack(args.profile)
        missing = stack is None and not args.stack
        if stack is None:
            stack = {tool: "unknown" for tool in TOOLS}
        stack.update(parse_stack(args.stack))
        if args.code and not os.path.isdir(args.code):
            raise PackError(f"--code {args.code}: no such folder")
        code = read_code(args.code, files, args.text) if args.code else None
        result = select(load_packs(args.stack_dir, args.standards_dir), files, stack, args.lens, args.all, read_guardrails(args.profile), code)
        text = render(*result, args.lens, missing)
    except (PackError, OSError) as error:
        print(f"packs.py: {error}", file=sys.stderr)
        return 2
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
