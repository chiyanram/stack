#!/usr/bin/env python3
"""The only writer of job state, and the gate of every stage.

  job.py init  <repo>                                   create <repo>/.ship (jobs, repos)
                                                        and keep it out of git through .git/info/exclude
  job.py new   <ship_dir> <job-id> <title>          create jobs/<id>/job.json
  job.py to    <job_dir> <stage>                        move the job to a stage
  job.py to    <job_dir> <ticket> <stage>              move a ticket to a stage
  job.py set   <job_dir> <path>=<json> [<path>=<json> ...]
  job.py push  <job_dir> <path>=<json>                  append to a list
  job.py show  <job_dir>                                print job.json
  job.py check <job_dir> <ticket> pushed               the push gate, run before `git push`: as `to pushed`
                                                        with no PR number yet; prints READY TO PUSH (exit 0)
  job.py tiny  <job_dir> <ticket>                       TINY: yes, or TINY: no and one `- <reason>` line each:
                                                        more than 2 files, 50 or more lines, or a CI, Terraform,
                                                        app-setting, auth, secret, identity or network file

`to` moves only when the stage's evidence is on disk. It prints `MOVED: <who> <stage>` (exit 0), or
`NOT MOVED: <who> <stage>` and one `- <what is missing>. <fix>` line per problem (exit 1). The evidence:

  job     research    questions.md
          interview   research.md, unless path.end is "map"
          spec        interview.md with `## Intent` and `## Path`, unless path.from is "spec", or path.short
                      and sort.py prints `short: allowed` for the job's `repos`
          design-review spec-lint.py passes; no design-review.md yet
          approval    spec-lint.py passes; with designs/option-*.md, a design-review.md that starts `VERDICT:`
          tickets     as approval, and approval.md names every `spec-N` of the spec; only a short job with
                      no `spec-N` and no ONE-WAY mark needs no approval.md
          done        every ticket is merged, or passed in a repo with no remote; retro.md. A job with
                      path.end and no ticket stops earlier, with no retro: `research` needs research.md; `prototype` needs interview.md;
                      `design` needs what approval needs, and approval.md's answer to every `spec-N`; `map` needs a
                      map.md with nothing under `## Open` and `## Not yet clear` and a line under `## Route`
  ticket  build       the job is at tickets; spec-lint.py passes; every `after` ticket is merged; the
                      worktree exists. Takes the checkout-guard.py snapshot of the main checkout when none is open.
          (every ticket stage from checks on: spec-lint.py still passes and approval.md still answers the spec)
          checks      build.md has a `## Slice N` section for every slice; checkout-guard.py prints
                      CHECKOUT: SAME for the builder turns since the last check. Changes the human says
                      are theirs are accepted with `checkout-guard.py accept`, a command of its own so
                      that the host can ask the human, and are listed in the ticket's `acceptedCheckout`
          review      no builder turn is unchecked; the last checks-N.md is RESULT: GREEN at the worktree's HEAD
          passed      as review, and the last round has review-code.md and a file for every lens in the
                      ticket's `lenses` (and security and observability for a diff that is not tiny, as `tiny` prints),
                      each `VERDICT: PASS` and `Reviewed:` at the worktree's HEAD; approval.md answers every
                      `## Decision` of the build log and the reviews
          pushed      as passed, so a CI fix is checked and reviewed again; the PR number is recorded; at
                      the first push, no other ticket is at build, checks, review or needs-human, or waits
                      with every `after` ticket merged
          ready       the ticket is pushed; as pushed; the base is recorded; ready.py prints READY
          merged      the ticket is at pushed or ready (job.py cannot see the forge: the lead agent checks it)
  `stopped` (job), `waiting` (ticket) and `needs-human` (both) need no evidence.

`set` and `push` never change a stage; a ticket they add starts at `waiting`. A job or ticket id is letters,
digits, `.`, `_` and `-`, so it cannot name a folder outside the job.
<path> is dotted; a ticket is addressed by id: tickets.t1.slices=2.
A value that is not valid JSON is stored as a string. `stop` is null or {"kind": …, "text": …};
job-files.md lists the kinds. Every write sets "updated".
"""
import contextlib, fcntl, glob, json, os, re, subprocess, sys, datetime

import decisions

HERE = os.path.dirname(os.path.abspath(__file__))
JOB_STAGES = ("queued", "research", "interview", "spec", "design-review", "approval", "tickets", "done", "stopped", "needs-human")
TICKET_STAGES = ("waiting", "build", "checks", "review", "passed", "pushed", "ready", "merged", "needs-human")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
ENDS = ("research", "design", "prototype", "map")
STOPS = ("awaiting-answers", "awaiting-approval", "awaiting-slice", "awaiting-push", "awaiting-merge", "needs-human")
ONE_WAY = re.compile(r"\bONE-WAY\b(?!:\s*(?:none|no|n/a)\b)", re.IGNORECASE)

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load(job_dir):
    with open(os.path.join(job_dir, "job.json")) as f:
        return json.load(f)

@contextlib.contextmanager
def locked(job_dir):
    """One writer at a time: two builders' turns that end together must not lose each other's update."""
    with open(os.path.join(job_dir, "job.json.lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)

def save(job_dir, job):
    job["updated"] = now()
    path = os.path.join(job_dir, "job.json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(job, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)

def parse(value):
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value

def walk(obj, keys, create=True):
    for k in keys:
        if isinstance(obj, list):
            match = [t for t in obj if isinstance(t, dict) and t.get("id") == k]
            if not match:
                if k.isdigit():
                    obj = obj[int(k)]
                    continue
                raise SystemExit(f"no item with id {k!r}")
            obj = match[0]
        else:
            if k not in obj:
                if not create:
                    raise SystemExit(f"no key {k!r}")
                obj[k] = {}
            obj = obj[k]
    return obj

def assign(job, expr, append=False):
    if "=" not in expr:
        raise SystemExit(f"expected <path>=<json>, got {expr!r}")
    path, value = expr.split("=", 1)
    *parents, last = path.split(".")
    target = walk(job, parents)
    if append:
        target.setdefault(last, []).append(parse(value))
    else:
        target[last] = parse(value)

def text(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return ""

def first_line(path):
    return (text(path).splitlines() or [""])[0].strip()

def last(folder, pattern, key):
    numbered = [(int(m.group(1)), p) for p in glob.glob(os.path.join(folder, pattern)) if (m := re.search(key, p))]
    return max(numbered)[1] if numbered else None

def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, text=True)

def lint(job_dir):
    found = run("spec-lint.py", job_dir)
    if found.returncode == 0:
        return []
    lines = [l[2:] for l in found.stdout.splitlines() if l.startswith("- ")]
    return lines or [f"spec-lint.py could not run: {(found.stderr or found.stdout).strip()}. Write spec.md first"]

def gate_ran(job_dir):
    if not glob.glob(os.path.join(job_dir, "designs", "option-*.md")):
        return []
    if first_line(os.path.join(job_dir, "design-review.md")).startswith("VERDICT:"):
        return []
    return ["the design was designed twice and design-review.md has no VERDICT line. Run the design review"]

def choices_answered(job_dir, ticket_dir=None):
    return [f"{did} has no `{did}: <answer>` line in approval.md (raised in {name}). Ask it and record the answer"
            for did, name in decisions.unanswered(job_dir, ticket_dir)]

def spec_follows_answers(job_dir):
    return [f"{did} was answered `{given}`, against the recommended `{rec}`, and the spec does not say `Decided: {given}`. "
            f"Rewrite the spec and design for `{given}`, add `Decided: {given}` to {did}, and lint again"
            for did, given, rec in decisions.against_recommendation(job_dir)]

def go_answered(job_dir, job):
    spec = text(os.path.join(job_dir, "spec.md"))
    if not os.path.exists(os.path.join(job_dir, "approval.md")):
        one_way = ONE_WAY.search(spec + text(os.path.join(job_dir, "design.md")))
        if job.get("path", {}).get("short") and not re.search(r"\bspec-\d+\b", spec) and not one_way:
            return []
        return ["approval.md is missing. Ask the approval questions and record each answer in it"]
    return choices_answered(job_dir) + spec_follows_answers(job_dir)

def short_allowed(job_dir, job):
    repos = as_list(job.get("repos"))
    if not repos:
        return ["`repos` is not recorded. Set repos to the job's repos, so that sort.py can check the short path"]
    found = run("sort.py", os.path.dirname(os.path.dirname(os.path.abspath(job_dir))), *repos)
    if found.returncode == 0:
        return []
    lines = [l[2:] for l in found.stdout.splitlines() if l.startswith("- ")] or [(found.stderr or found.stdout).strip()]
    return [f"the short path is not allowed: {l}" for l in lines] + ["Set path.short=false and take the normal path"]

def as_list(value):
    """A list from job.json, which may hold text such as "none" or "t1, t2" where a list belongs."""
    if isinstance(value, str):
        value = re.split(r"[,\s]+", value.strip())
    return [v for v in value or [] if isinstance(v, str) and v and v.lower() != "none"]

def has_remote(wt):
    found = subprocess.run(["git", "-C", wt, "remote"], capture_output=True, text=True)
    return found.returncode != 0 or bool(found.stdout.strip())

def map_problems(job_dir):
    """A map is done when no question is open, nothing is unclear and the route is written."""
    parts, name = {}, None
    for line in text(os.path.join(job_dir, "map.md")).splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
            parts[name] = []
        elif name and line.strip() and not re.match(r"\s*(?:[-*]|\d+[.)])?\s*(none|nothing)\b\W*$", line, re.IGNORECASE):
            parts[name].append(line.strip())  # a bullet, a numbered line or prose: each counts
    if not parts:
        return ["map.md is missing. Chart the map first"]
    problems = [f"map.md has {len(parts[h])} item(s) under `## {t}`. Settle one question per session until none is left"
                for h, t in (("open", "Open"), ("not yet clear", "Not yet clear")) if parts.get(h)]
    if not problems and not parts.get("route"):
        problems.append("map.md has no line under `## Route`. Write the changes in order")
    return problems

def job_problems(job_dir, job, stage):
    has = lambda name: os.path.exists(os.path.join(job_dir, name))
    if stage == "research":
        return [] if has("questions.md") else ["questions.md is missing. Write the research questions"]
    if stage == "interview":
        if job.get("path", {}).get("end") == "map":
            return []
        return [] if has("research.md") else ["research.md is missing. Spawn the researcher"]
    if stage == "spec":
        path = job.get("path", {})
        if path.get("from") == "spec":
            return []
        if path.get("short"):
            return short_allowed(job_dir, job)
        notes = text(os.path.join(job_dir, "interview.md"))
        return [f"interview.md has no `{h}` section. Finish the interview" for h in ("## Intent", "## Path")
                if not re.search(rf"^{h}\b", notes, re.MULTILINE)]
    if stage == "design-review":
        return lint(job_dir) + (["design-review.md exists: the design review runs once per job. Go to plan approval"] if has("design-review.md") else [])
    if stage == "approval":
        return lint(job_dir) + gate_ran(job_dir)
    if stage == "tickets":
        return lint(job_dir) + gate_ran(job_dir) + go_answered(job_dir, job)
    if stage == "done":
        end = job.get("path", {}).get("end") if not job.get("tickets") else None
        if end == "research":
            return [] if has("research.md") else ["research.md is missing. Spawn the researcher"]
        if end == "prototype":
            return [] if has("interview.md") else ["interview.md is missing. Record the question, the pick and the branch in it"]
        if end == "design":
            return lint(job_dir) + gate_ran(job_dir) + choices_answered(job_dir)
        if end == "map":
            return map_problems(job_dir)
        if end:
            return [f"path.end is {end!r}. It is one of {', '.join(ENDS)}, or not set"]
        open_ = [t.get("id") for t in job.get("tickets", []) if t.get("stage") != "merged"
                 and not (t.get("stage") == "passed" and os.path.isdir(t.get("worktree") or "") and not has_remote(t["worktree"]))]
        if not job.get("tickets"):
            return ["the job has no ticket"]
        if open_:
            return [f"{', '.join(open_)} not merged (or passed, in a repo with no remote). Finish every ticket first"]
        return [] if has("retro.md") else ["retro.md is missing. Run the retro first (methods/retro.md)"]
    return []

def head(wt):
    found = subprocess.run(["git", "-C", wt, "rev-parse", "HEAD"], capture_output=True, text=True)
    return found.stdout.strip() if found.returncode == 0 else ""

def same_commit(sha, full):
    return bool(re.fullmatch(r"[0-9a-f]{7,40}", sha or "")) and bool(full) and full.startswith(sha)

def main_checkout(wt):
    found = subprocess.run(["git", "-C", wt, "worktree", "list", "--porcelain"], capture_output=True, text=True)
    lines = found.stdout.splitlines() if found.returncode == 0 else []
    return lines[0][len("worktree "):] if lines and lines[0].startswith("worktree ") else ""

def last_checks(ticket, ticket_dir):
    """(path, first line, True when it ran at the worktree's HEAD) of the last checks file, or None."""
    path = last(ticket_dir, "checks-*.md", r"checks-(\d+)\.md$")
    if path is None:
        return None
    found = re.search(r"^# Checks at (\S+)", text(path), re.MULTILINE)
    return path, first_line(path), bool(found) and same_commit(found.group(1), head(ticket.get("worktree") or ""))

def guard_problems(ticket, state):
    guard = os.path.join(HERE, "checkout-guard.py")
    repo = main_checkout(ticket.get("worktree") or "")
    found = run("checkout-guard.py", "check", repo, state)
    if found.returncode == 0:
        return []
    lines = [l[2:] for l in found.stdout.splitlines() if l.startswith("- ")] or [(found.stderr or found.stdout).strip()]
    return [f"the main checkout changed during the build: {l}" for l in lines] + [
        f"Ask the human whether that change is theirs. On their yes run `python3 {guard} accept {repo} {state}`, "
        "a command of its own so that the host can ask them, then this again"]

def checkout_problems(ticket, ticket_dir):
    """The builder's turns since the last clean check left the main checkout as it was."""
    tid, state = ticket.get("id"), os.path.join(ticket_dir, "checkout.json")
    checked = os.path.join(ticket_dir, "checked.json")
    guard = os.path.join(HERE, "checkout-guard.py")
    repo = main_checkout(ticket.get("worktree") or "")
    run_accept = f"On their yes run `python3 {guard} accept {repo} {state}`, a command of its own so that the host can ask them, then this again"
    if not os.path.exists(state):
        checks = last_checks(ticket, ticket_dir)
        if (checks and checks[2]) or (checks is None and ticket.get("stage") == "checks"):
            # no builder turn moved HEAD since the last check; the snapshot taken then shows any other change
            return guard_problems(ticket, checked) if os.path.exists(checked) else []
        if ticket.get("stage") == "waiting":
            return [f"the ticket was never at `build`. Start every builder turn with `to {tid} build`"]
        return [f"the worktree changed since the last checks and no snapshot covers that builder turn: every builder turn starts with `to {tid} build`",
                f"Ask the human whether the main checkout is as they left it. {run_accept}"]
    return guard_problems(ticket, state)

# A file of these kinds keeps a diff from being tiny, whatever its size (tickets.md step 4). A name match is
# deliberately broad: a false "not tiny" only adds two reviewers.
NOT_TINY = (
    ("a CI", re.compile(r"(^|/)\.github/|(^|/)[^/]*\.gitlab-ci\.yml$")),
    ("a Terraform", re.compile(r"\.(tf|tfvars)$|(^|/)\.terraform\.lock\.hcl$")),
    ("an app-setting", re.compile(r"(^|/)(application[^/]*\.(ya?ml|properties)|bootstrap[^/]*\.ya?ml|local\.settings\.json|host\.json)$")),
    ("an auth, secret, identity or network", re.compile(r"auth|secret|credential|identity|token|security|network|firewall|cors|tls|cert", re.I)),
)

def tiny_reasons(ticket):
    """Why the diff since the base is not tiny: more than 2 files, 50 or more changed lines, or a file of a kind
    in NOT_TINY. Empty when it is tiny, or when the base is not recorded."""
    wt, base = ticket.get("worktree") or "", ticket.get("base")
    if not base:
        return []
    found = subprocess.run(["git", "-C", wt, "diff", "--numstat", f"{base}...HEAD"], capture_output=True, text=True)
    if found.returncode != 0:
        return []
    rows = [line.split("\t") for line in found.stdout.splitlines() if line.strip()]
    changed = sum(int(a) + int(d) for a, d, *_ in rows if a.isdigit() and d.isdigit())
    reasons = [f"{len(rows)} files changed, at most 2 are tiny"] if len(rows) > 2 else []
    reasons += [f"{changed} lines changed, under 50 are tiny"] if changed >= 50 else []
    for path in (row[-1] for row in rows if len(row) >= 3):
        kind = next((name for name, pattern in NOT_TINY if pattern.search(path)), None)
        if kind:
            reasons.append(f"{path} is {kind} file")
    return reasons

def tiny_diff(ticket):
    return not tiny_reasons(ticket)

def tiny(job_dir, args):
    """job.py tiny <job_dir> <ticket>: whether the ticket's diff is tiny, with the reasons when it is not."""
    if len(args) != 1:
        raise SystemExit("usage: job.py tiny <job_dir> <ticket>")
    ticket = next((t for t in load(job_dir).get("tickets", []) if t.get("id") == args[0]), None)
    if ticket is None:
        print(f"job.py: no ticket {args[0]!r} in job.json", file=sys.stderr)
        return 2
    reasons = tiny_reasons(ticket)
    print("TINY: no" if reasons else "TINY: yes")
    for reason in reasons:
        print(f"- {reason}")
    return 0

def review_problems(job, ticket, ticket_dir):
    round_dir = last(ticket_dir, "round-*", r"round-(\d+)$")
    if round_dir is None:
        return ["no review round. Run the round"]
    lenses = {"code"} | {os.path.basename(p)[len("review-"):-len(".md")] for p in glob.glob(os.path.join(round_dir, "review-*.md"))}
    lenses |= set(as_list(ticket.get("lenses")))
    if not tiny_diff(ticket):
        lenses |= {"security", "observability"}  # tickets.md step 4: only a tiny diff gets the code lens alone
    problems, at = [], head(ticket.get("worktree", ""))
    for lens in sorted(lenses):
        name = f"{os.path.basename(round_dir)}/review-{lens}.md"
        lines = text(os.path.join(round_dir, f"review-{lens}.md")).splitlines()
        if not lines:
            problems.append(f"{name} is missing. Spawn that reviewer")
        elif lines[0].strip() != "VERDICT: PASS":
            problems.append(f"{name} is `{lines[0].strip()}`, not VERDICT: PASS")
        else:
            sha = next((l.split(":", 1)[1].strip() for l in lines[1:3] if l.startswith("Reviewed:")), "")
            if not same_commit(sha, at):
                problems.append(f"{name} reviewed {sha[:7] or 'no commit'}, and the worktree is at {at[:7]}. Run a new round")
    return problems

def ticket_problems(job_dir, job, ticket, stage, pre_push=False):
    tid = ticket.get("id")
    ticket_dir = os.path.join(job_dir, "tickets", tid)
    if stage in ("waiting", "needs-human"):
        return []
    if job.get("stage") != "tickets":
        return [f"the job is at `{job.get('stage')}`, not `tickets`. Move the job first: `to tickets`"]
    pr = (ticket.get("pr") or {}).get("number")
    no_pr = [] if pr else [f"no PR number is recorded. Set tickets.{tid}.pr after the push"]
    no_wt = [] if os.path.isdir(ticket.get("worktree") or "") else [
        f"the worktree {ticket.get('worktree') or '(not recorded)'} does not exist. Make it and set tickets.{tid}.worktree"]
    if stage == "build":
        problems = lint(job_dir) + go_answered(job_dir, job)
        stages = {t.get("id"): t.get("stage") for t in job.get("tickets", [])}
        problems += [f"{a} is `{stages.get(a, 'unknown')}`, not merged. {tid} waits for it" for a in as_list(ticket.get("after"))
                     if stages.get(a) != "merged"]
        return problems + no_wt
    if stage != "merged" and no_wt:
        return no_wt
    if stage in ("checks", "review", "passed", "pushed", "ready"):
        spec = lint(job_dir) + go_answered(job_dir, job)
        if spec:
            return spec + ["The spec changed after the tickets started: fix it and get its answers before the ticket moves on"]
    if stage == "ready" and ticket.get("stage") not in ("pushed", "ready"):
        return [f"{tid} is `{ticket.get('stage')}`. Only a pushed ticket gets the ready check: push it first"]
    if stage == "checks":
        slices, build = ticket.get("slices"), text(os.path.join(ticket_dir, "build.md"))
        if not isinstance(slices, int) or slices < 1:
            return [f"the slice count is not recorded. Set tickets.{tid}.slices"]
        missing = [str(n) for n in range(1, slices + 1) if not re.search(rf"^## Slice {n}\b", build, re.MULTILINE)]
        problems = [f"build.md has no `## Slice {', '.join(missing)}` section. Spawn the builder again"] if missing else []
        return problems + checkout_problems(ticket, ticket_dir)
    if stage in ("review", "passed", "pushed", "ready"):
        if os.path.exists(os.path.join(ticket_dir, "checkout.json")):
            return [f"the builder's last turn is not checked. Run `to {tid} checks` first"]
        checks = last_checks(ticket, ticket_dir)
        if checks is None:
            return ["no checks file. Run the checks"]
        name = os.path.basename(checks[0])
        if checks[1] != "RESULT: GREEN":
            return [f"{name} is `{checks[1]}`, not RESULT: GREEN"]
        if not checks[2]:
            return [f"{name} did not run at the worktree's HEAD ({head(ticket.get('worktree') or '')[:7]}). Run the checks again"]
        if stage == "review":
            return []
        problems = review_problems(job, ticket, ticket_dir) + choices_answered(job_dir, ticket_dir)
        if stage == "passed":
            return problems
        if stage == "pushed":
            stages = {t.get("id"): t.get("stage") for t in job.get("tickets", [])}
            startable = lambda t: t.get("stage") == "waiting" and all(stages.get(a) == "merged" for a in as_list(t.get("after")))
            busy = [] if ticket.get("pushes") else [
                f"{t.get('id')} is `{t.get('stage')}`" + (" and can start" if t.get("stage") == "waiting" else "")
                for t in job.get("tickets", [])
                if t.get("id") != tid and (t.get("stage") in ("build", "checks", "review", "needs-human") or startable(t))]
            pr_needed = [] if pre_push else no_pr
            return problems + pr_needed + ([f"{', '.join(busy)}. Every ticket built with {tid} passes before the first push"] if busy else [])
        if problems:
            return problems
        if no_pr or not ticket.get("base"):
            return no_pr + ([] if ticket.get("base") else [f"the base is not recorded. Set tickets.{tid}.base to BASE_REF"])
        found = run("ready.py", "--job-dir", job_dir, "--ticket-dir", ticket_dir, "--wt", ticket.get("worktree") or "", "--base", ticket["base"])
        if found.returncode == 0:
            return []
        return [l[2:] for l in found.stdout.splitlines() if l.startswith("- ")] or [(found.stderr or found.stdout).strip()]
    if stage == "merged":
        if ticket.get("stage") not in ("pushed", "ready", "merged"):
            return [f"{tid} is `{ticket.get('stage')}`. Only a pushed or ready ticket whose PR the forge shows as merged moves to merged"]
        return no_pr
    return []

def check(job_dir, args):
    """job.py check <job_dir> <ticket> pushed: the push gate before `git push`, with no PR number yet."""
    if len(args) != 2 or args[1] != "pushed":
        raise SystemExit("usage: job.py check <job_dir> <ticket> pushed")
    job = load(job_dir)
    ticket = next((t for t in job.get("tickets", []) if t.get("id") == args[0]), None)
    if ticket is None or not ID.match(args[0]):
        print(f"job.py: no ticket {args[0]!r} in job.json", file=sys.stderr)
        return 2
    problems = ticket_problems(job_dir, job, ticket, "pushed", pre_push=True)
    if problems:
        print(f"NOT READY TO PUSH: {args[0]}")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print(f"READY TO PUSH: {args[0]}")
    return 0

def move(job_dir, args):
    """job.py to <job_dir> [<ticket>] <stage>. Returns the exit code."""
    if len(args) not in (1, 2):
        raise SystemExit(__doc__)
    job = load(job_dir)
    if len(args) == 1:
        who, stage, known, holder = "job", args[0], JOB_STAGES, job
        problems = job_problems(job_dir, job, stage) if stage in known else []
    else:
        who, stage, known = args[0], args[1], TICKET_STAGES
        holder = next((t for t in job.get("tickets", []) if t.get("id") == who), None)
        if holder is None or not ID.match(who):
            print(f"job.py: no ticket {who!r} in job.json", file=sys.stderr)
            return 2
        problems = ticket_problems(job_dir, job, holder, stage) if stage in known else []
    if stage not in known:
        print(f"job.py: {stage!r} is not a stage of a {'job' if who == 'job' else 'ticket'}: {', '.join(known)}", file=sys.stderr)
        return 2
    if problems:
        print(f"NOT MOVED: {who} {stage}")
        for problem in problems:
            print(f"- {problem}")
        return 1
    if who != "job":
        state = os.path.join(job_dir, "tickets", who, "checkout.json")
        checked = os.path.join(job_dir, "tickets", who, "checked.json")
        if stage == "build" and not os.path.exists(state):
            os.makedirs(os.path.dirname(state), exist_ok=True)
            taken = run("checkout-guard.py", "snapshot", main_checkout(holder["worktree"]), state)
            if taken.returncode != 0:
                print(f"NOT MOVED: {who} {stage}\n- checkout-guard.py could not take the snapshot: {(taken.stderr or taken.stdout).strip()}")
                return 1
            if os.path.exists(checked):
                os.remove(checked)
        if stage == "checks":
            for path in (state, checked):
                try:
                    accepted = json.loads(text(path)).get("accepted") or [] if os.path.exists(path) else []
                except ValueError:
                    accepted = []
                if accepted:
                    holder["acceptedCheckout"] = (holder.get("acceptedCheckout") or []) + accepted
            if os.path.exists(state):
                os.remove(state)
            # the checkout as checked: a later turn that skips `to build` is compared with it
            run("checkout-guard.py", "snapshot", main_checkout(holder["worktree"]), checked)
        if stage == "pushed" and holder.get("stage") != "pushed":
            holder["pushes"] = (holder.get("pushes") or 0) + 1
    holder["stage"] = stage
    save(job_dir, job)
    print(f"MOVED: {who} {stage}")
    return 0

def stages(job):
    return job.get("stage"), {t.get("id"): t.get("stage") for t in job.get("tickets", []) if isinstance(t, dict)}

def keep_stages(job, before):
    """set and push never move a stage: only `to` does, with its evidence."""
    job_stage, tickets = before
    if job.get("stage") != job_stage:
        raise SystemExit("job.py: set cannot change a stage. Use `job.py to <job_dir> <stage>`")
    for ticket in job.get("tickets", []):
        if not isinstance(ticket, dict):
            continue
        tid = ticket.get("id")
        if tid in tickets:
            if ticket.get("stage") != tickets[tid]:
                raise SystemExit(f"job.py: set cannot change a stage. Use `job.py to <job_dir> {tid} <stage>`")
        elif not ID.match(str(tid)):
            raise SystemExit(f"job.py: ticket id {tid!r} is not letters, digits, `.`, `_` or `-`")
        elif ticket.setdefault("stage", "waiting") != "waiting":
            raise SystemExit(f"job.py: a new ticket starts at `waiting`. Use `job.py to <job_dir> {tid} <stage>` after")


def init(repo):
    """Create the repo's .ship folder once; never overwrite jobs or profiles."""
    ship = os.path.join(repo, ".ship")
    for sub in ("jobs", "repos"):
        os.makedirs(os.path.join(ship, sub), exist_ok=True)
    found = subprocess.run(["git", "-C", repo, "rev-parse", "--git-common-dir"], capture_output=True, text=True)
    git_dir = found.stdout.strip() if found.returncode == 0 else ""
    if git_dir:
        exclude = os.path.join(git_dir if os.path.isabs(git_dir) else os.path.join(repo, git_dir), "info", "exclude")
        os.makedirs(os.path.dirname(exclude), exist_ok=True)
        lines = open(exclude).read().splitlines() if os.path.exists(exclude) else []
        if ".ship/" not in lines:
            with open(exclude, "a") as f:
                f.write(("" if not lines or lines[-1] == "" else "\n") + ".ship/\n")
    print(ship)


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    cmd, where = argv[1], argv[2]
    if cmd == "init":
        init(where)
        return
    if cmd == "new":
        ship_dir, job_id, title = where, argv[3], " ".join(argv[4:])
        if not ID.match(job_id):
            raise SystemExit(f"job.py: job id {job_id!r} is not letters, digits, `.`, `_` or `-`")
        job_dir = os.path.join(ship_dir, "jobs", job_id)
        if os.path.exists(os.path.join(job_dir, "job.json")):
            raise SystemExit(f"job exists: {job_id}")
        os.makedirs(job_dir, exist_ok=True)
        save(job_dir, {"id": job_id, "title": title, "stage": "queued", "stop": None,
                       "path": {}, "repos": [], "tickets": []})
        print(job_dir)
        return
    if cmd == "to":
        with locked(where):
            sys.exit(move(where, argv[3:]))
    if cmd == "check":
        sys.exit(check(where, argv[3:]))
    if cmd == "tiny":
        sys.exit(tiny(where, argv[3:]))
    with locked(where):
        edit(where, cmd, argv)

def edit(where, cmd, argv):
    job = load(where)
    before = stages(job)
    if cmd == "set":
        for expr in argv[3:]:
            assign(job, expr)
    elif cmd == "push":
        for expr in argv[3:]:
            assign(job, expr, append=True)
    elif cmd == "show":
        print(json.dumps(job, indent=2))
        return
    else:
        raise SystemExit(__doc__)
    keep_stages(job, before)
    stop = job.get("stop")
    if stop is not None and not (isinstance(stop, dict) and stop.get("kind") in STOPS
                                 and isinstance(stop.get("text"), str) and stop["text"].strip()):
        raise SystemExit('job.py: stop must be null or {"kind": "<' + "|".join(STOPS) + '>", "text": "<what the human does next, in one line>"}')
    save(where, job)

if __name__ == "__main__":
    try:
        main(sys.argv)
    except FileNotFoundError as error:
        raise SystemExit(f"job.py: {error.filename}: no such file. Check the job folder, or create the job with `new`")
    except json.JSONDecodeError as error:
        raise SystemExit(f"job.py: job.json is not valid JSON ({error}). Only job.py writes it: restore it from its last good state")
    except (TypeError, AttributeError, IndexError, KeyError) as error:
        raise SystemExit(f"job.py: cannot apply {' '.join(sys.argv[1:4])!r}: {error}. Check the path and the value")
