#!/usr/bin/env python3
"""Summarise one run's transcript for the leak audit and the never-opened report.

  audit.py <events.json> [<events.json> ...]

Each file is a saved page of the session's transcript events (system, user and assistant kinds). Prints the start
cwd, the skills the session was offered, then each tool call (subagent calls are marked with their parent), and at
the end the files it opened and the skills it invoked.
"""
import json
import re
import sys

PATH_ARGS = ("file_path", "path", "notebook_path")
READER = re.compile(r"\b(?:cat|head|tail|sed|less|nl|awk)\b")
PATHISH = re.compile(r"(?<![\w*])((?:[\w.-]+/)*[\w.-]+\.(?:md|py|sh|java|kts|toml|xml|yml|json))\b")


def events(paths):
    for path in paths:
        text = open(path).read()
        try:
            raw = json.loads(text)
            text = raw[0]["text"] if isinstance(raw, list) else text
        except ValueError:
            pass
        yield from json.loads(text[text.index("{"):text.rindex("}") + 1])["ccr"]["data"]


def main(paths):
    opened, skills, init = set(), [], None
    for e in events(paths):
        for kind in ("system", "assistant"):
            if kind not in e:
                continue
            body = e[kind].get("internal_anthropic_catchall", e[kind])
            if kind == "system" and body.get("subtype") == "init" and init is None:
                init = body
                print("CWD", body.get("cwd"), "MODEL", body.get("model"))
                offered = body.get("skills", [])
                print("OFFERED", ", ".join(offered) if isinstance(offered, list) else offered)
            if kind != "assistant":
                continue
            parent = body.get("parent_tool_use_id")
            for block in body.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name, args = block["name"], block["input"]
                tag = "  sub " if parent else ""
                print(f"{tag}{name} {json.dumps(args)[:160]}")
                for key in PATH_ARGS:
                    if key in args and name in ("Read", "NotebookRead"):
                        opened.add(args[key])
                if name == "Skill":
                    skills.append(args.get("skill"))
                if name == "Bash":
                    for part in re.split(r"&&|;|\|", args.get("command", "")):
                        if READER.search(part):
                            opened.update(PATHISH.findall(part))
    print("\nSKILLS INVOKED", skills)
    print("OPENED", len(opened))
    for path in sorted(opened):
        print(" ", path)


if __name__ == "__main__":
    main(sys.argv[1:])
