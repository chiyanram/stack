#!/usr/bin/env python3
"""Say whether a job may take the short path, from facts the LLM must not judge by feel.

  sort.py <ship_dir> <repo> [<repo> ...]

Reads <ship_dir>/repos/<repo>.md for each repo the job touches. The short path is refused when:
  - the job touches more than one repo
  - a profile's `stack:` line is missing, `unknown`, or names a tool as `unknown`
    (a new repo: its framework, versions and build tool are interview questions)

Prints `short: allowed`, or `short: no` and one `- <reason>` line per reason.
The LLM still judges the rest (a few lines, behaviour plain from the text, nothing on one-way.md).

Exit 0 allowed, 1 refused, 2 a usage error or a missing profile.
"""
import os
import sys


def stack_reason(profile_path, repo):
    with open(profile_path) as f:
        lines = [line.strip().lstrip("-*").strip() for line in f]  # `- stack: …` as the profile lists it
    stack = next((line[len("stack:"):].strip() for line in lines if line.startswith("stack:")), None)
    if not stack or stack == "unknown":
        return f"{repo}: profile stack: unknown (a new repo; its stack is an interview question)"
    unknown = [item.split("=")[0].strip() for item in stack.split(",") if item.strip().endswith("=unknown")]
    if unknown:
        return f"{repo}: profile stack: {', '.join(unknown)} unknown"
    return None


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    ship, repos = argv[1], argv[2:]
    reasons = []
    if len(repos) > 1:
        reasons.append(f"the job touches {len(repos)} repos")
    for repo in repos:
        profile = os.path.join(ship, "repos", f"{repo}.md")
        if not os.path.exists(profile):
            print(f"sort: no profile {profile}; write it first (step 2)", file=sys.stderr)
            return 2
        reason = stack_reason(profile, repo)
        if reason:
            reasons.append(reason)
    if reasons:
        print("short: no")
        for reason in reasons:
            print(f"- {reason}")
        return 1
    print("short: allowed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
