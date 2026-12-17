#!/usr/bin/env python3
"""Decide whether a ticket is ready for the human's merge: READY or ESCALATE.

It escalates when:
  - a Decision has no answer in approval.md: a `spec-N` the spec names, or a `## Decision <id>` heading
    in the build log or a review
    (a job with nothing to ask at plan approval has no approval.md; that is no answer to any Decision)
  - the last review round is missing, or a review in it is not PASS
  - the patch changed after review: the patch-id of BASE...<Reviewed SHA> differs from BASE...HEAD
  - the last checks file is not GREEN
  - the build log declines a finding ("declined: <reason>", or a line that starts with "Declined"), in any
    section but `## Slice N` and `## Noticed, not touched`
    (a review round, a CI round, a rework)

Prints READY or ESCALATE on the first line, then one `- <reason>` line per reason. job.py runs it when a
ticket moves to `ready`.
Exit 0 READY, 1 ESCALATE, 2 when it cannot decide (missing files, git failure).
"""
import argparse
import glob
import os
import re
import subprocess
import sys

DECISION = re.compile(r"^## Decision ([a-z]+-\d+)", re.MULTILINE)
SPEC_CHOICE = re.compile(r"\bspec-\d+\b")
# The builder's verdict on an item: "declined: <reason>", or a line that starts with "Declined". The word in
# running text ("the card is declined") is not a verdict.
DECLINED = re.compile(r"^\W*declin(e|ed|es|ing)\b|\bdeclined\s*:", re.IGNORECASE)


class Undecidable(Exception):
    pass


def read(path):
    try:
        with open(path) as file:
            return file.read()
    except OSError as error:
        raise Undecidable(f"cannot read {path}: {error}") from error


def git(wt, *args):
    result = subprocess.run(["git", "-C", wt, *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise Undecidable(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def patch_id(wt, base, rev):
    diff = git(wt, "diff", f"{base}...{rev}")
    if not diff:
        return ""
    result = subprocess.run(["git", "-C", wt, "patch-id", "--stable"], input=diff, capture_output=True, text=True)
    if result.returncode != 0:
        raise Undecidable(f"git patch-id failed: {result.stderr.strip()}")
    return result.stdout.split(" ")[0]


def unanswered_choices(job_dir, ticket_dir):
    go_path = os.path.join(job_dir, "approval.md")
    go = read(go_path) if os.path.exists(go_path) else ""
    sources = [os.path.join(job_dir, "spec.md"), os.path.join(ticket_dir, "build.md")]
    sources += sorted(glob.glob(os.path.join(ticket_dir, "round-*", "review-*.md")))
    reasons = []
    for path in sources:
        if not os.path.exists(path):
            continue
        found = DECISION.findall(read(path))
        if path.endswith("spec.md"):
            found += [c for c in SPEC_CHOICE.findall(read(path)) if c not in found]
        for choice in found:
            if not re.search(rf"\b{re.escape(choice)}\b[*_`]*\s*:\s*\S", go):
                reasons.append(f"Decision {choice} ({os.path.basename(path)}) has no `{choice}: <answer>` line in approval.md")
    return reasons


def last(ticket_dir, pattern, key):
    found = glob.glob(os.path.join(ticket_dir, pattern))
    numbered = [(int(m.group(1)), path) for path in found if (m := re.search(key, path))]
    return max(numbered)[1] if numbered else None


def review_reasons(ticket_dir, wt, base):
    round_dir = last(ticket_dir, "round-*", r"round-(\d+)$")
    if round_dir is None:
        return ["no review round"]
    reviews = sorted(glob.glob(os.path.join(round_dir, "review-*.md")))
    if not reviews:
        return [f"{os.path.basename(round_dir)} has no review file"]
    reasons, head = [], patch_id(wt, base, "HEAD")
    for path in reviews:
        name = os.path.basename(path)
        lines = read(path).splitlines()
        if not lines or lines[0].strip() != "VERDICT: PASS":
            reasons.append(f"{name} is not PASS")
            continue
        sha = next((line.split(":", 1)[1].strip() for line in lines[1:3] if line.startswith("Reviewed:")), None)
        if not sha:
            reasons.append(f"{name} has no Reviewed: line")
        elif patch_id(wt, base, sha) != head:
            reasons.append(f"the patch changed after {name} reviewed {sha[:7]}")
    return reasons


def checks_reasons(ticket_dir):
    path = last(ticket_dir, "checks-*.md", r"checks-(\d+)\.md$")
    if path is None:
        return ["no checks file"]
    first = (read(path).splitlines() or [""])[0].strip()
    return [] if first == "RESULT: GREEN" else [f"{os.path.basename(path)} is {first or 'empty'}"]


def declined_reasons(ticket_dir):
    path = os.path.join(ticket_dir, "build.md")
    if not os.path.exists(path):
        return []
    reasons, in_round = [], False
    for line in read(path).splitlines():
        if line.startswith("## "):
            in_round = not re.match(r"## (Slice\b|Noticed\b)", line)
        elif in_round and DECLINED.search(line):
            reasons.append(f"a finding was declined: {line.strip()[:120]}")
    return reasons


def decide(job_dir, ticket_dir, wt, base):
    return (
        unanswered_choices(job_dir, ticket_dir)
        + review_reasons(ticket_dir, wt, base)
        + checks_reasons(ticket_dir)
        + declined_reasons(ticket_dir)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Decide READY or ESCALATE for one ticket.")
    parser.add_argument("--job-dir", required=True)
    parser.add_argument("--ticket-dir", required=True)
    parser.add_argument("--wt", required=True, help="the ticket's worktree")
    parser.add_argument("--base", required=True, help="BASE_REF")
    args = parser.parse_args(argv)
    try:
        if args.base.startswith("-"):
            raise Undecidable(f"{args.base!r} is not a base ref")
        git(args.wt, "rev-parse", "--verify", "--quiet", "--end-of-options", args.base + "^{commit}")
        reasons = decide(args.job_dir, args.ticket_dir, args.wt, args.base)
    except Undecidable as error:
        print(f"ready: {error}", file=sys.stderr)
        return 2
    text = "READY\n" if not reasons else "ESCALATE\n" + "".join(f"- {reason}\n" for reason in reasons)
    print(text, end="")
    return 0 if not reasons else 1


if __name__ == "__main__":
    sys.exit(main())
