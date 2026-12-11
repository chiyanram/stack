#!/usr/bin/env python3
"""Run one eval task against a pinned kit, headless, with a simulated operator.

  run.py --kit <git ref> --task <task dir> --out <run dir> [--runs N] [--kit-repo <path>] [--patch <file>]

Each run: a scratch git repo with the kit at <ref> as project skills and agents (.claude/, excluded from git),
then `claude -p` with the task prompt, then `claude -p --resume` with the operator's answers until the job's
stop or stage matches the task's `until`, or a cap hits. A `needs-human` stop goes to the operator too, and counts as
an extra stop. `--patch` (an arm) is applied with `git apply` to the kit copy inside the scratch repo, never to the
kit repo; its paths are kit-repo paths (`a/skills/...`, or `a/.agents/skills/...` for an older kit). Every turn's JSON, each question and answer, a copy of
the job folder and run.json land in <out>/r<N>/. The task's grade.py runs last when it exists.
"""
import argparse
import datetime
import json
import os
import tempfile
import shutil
import subprocess
import sys
import tarfile
import io
import time

EVAL = os.path.dirname(os.path.abspath(__file__))
KIT_REPO = os.path.dirname(EVAL)
SCRATCH = os.environ.get("EVAL_SCRATCH") or os.path.join(tempfile.gettempdir(), "factory-eval-runs")


def sh(args, cwd=None, **kw):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True, **kw).stdout


GIT = ["status", "log", "diff", "show", "rev-parse", "ls-files", "ls-tree", "branch", "remote", "add", "commit",
       "checkout", "switch", "restore", "stash", "tag", "merge", "rm", "mv", "blame", "grep", "describe", "cat-file",
       "symbolic-ref", "reset", "check-ignore", "config --get", "config user.name", "config user.email",
       # the factory makes a worktree per ticket; fetch writes only into this repo's .git
       "worktree", "fetch", "merge-base", "rev-list"]


def tools(repo):
    """Least privilege. No Write or Edit rule: a bare one allows writes anywhere on disk; acceptEdits alone allows
    writes inside the scratch repo only. A compound command runs only when each part matches a rule."""
    # macOS links /var to /private/var: an agent may name the repo either way, so each rule takes both.
    roots = sorted({repo, os.path.realpath(repo)})
    kit = [r for root in roots for skills in [os.path.join(root, ".claude", "skills")]
           for r in (f"Bash(python3 {skills}/*)", f"Bash(bash {skills}/*)", f"Bash({skills}/*)")]
    kit += ["Bash(python3 .claude/skills/*)", "Bash(bash .claude/skills/*)", "Bash(.claude/skills/*)"]
    toolchain = ["Bash(java *)", "Bash(javac *)", "Bash(/usr/libexec/java_home *)", "Bash(docker *)",
                 "Bash(docker-compose *)", "Bash(curl *)", "Bash(gradle *)", "Bash(./gradlew *)",
                 "Bash(which *)", "Bash(tail *)", "Bash(head *)", "Bash(wc *)"]
    # Never `Bash(git *)`: `git -C <any dir> init` writes outside the repo (proved). Plain git runs in the repo.
    # The builder works in worktrees next to the repo: <repo>.factory/<job>-<ticket> (SKILL.md, Tickets).
    wts = [root + ".factory" for root in roots]
    worktree = [r for wt in wts for r in (f"Bash(git -C {wt}/* *)", f"Bash({wt}/*/gradlew *)", f"Bash(cd {wt}/*)")]
    git = [*(f"Bash(git -C {root} *)" for root in roots), *worktree, *(f"Bash(git {c})" for c in GIT), *(f"Bash(git {c} *)" for c in GIT)]
    # Reads stay in the scratch repo (allowed by default as the working dir) and the toolchain caches. A bare
    # Read/Glob/Grep rule reads anywhere: run E3-a grepped ~/workspace and copied another repo's versions.
    reads = [f"{tool}(/{os.path.expanduser(d)}/**)" for tool in ("Read", "Glob", "Grep")
             for d in ("~/.gradle", "~/.m2")]
    return [*reads, "Agent", "Task", "Skill", *kit, *toolchain, *git,
            "Bash(ls)",
            "WebFetch(domain:repo1.maven.org)", "WebFetch(domain:repo.maven.apache.org)",
            "WebFetch(domain:search.maven.org)"]


def denied():
    """curl may probe, never save: an allowed curl with -o writes anywhere on disk (proved). `-*o *` catches -sSo."""
    return ["AskUserQuestion", "Bash(git *--global*)", "Bash(git *--system*)", "Bash(git *--git-dir*)",
            "Bash(git *--work-tree*)", "Bash(curl *-o*)", "Bash(curl *-*o *)", "Bash(curl *-O*)", "Bash(curl *--output*)",
            "Bash(curl *--remote-name*)"]


def make_repo(task, task_dir, kit_repo, ref, dest, patch=None):
    start = task["start"]
    if start == "empty":
        os.makedirs(dest)
        sh(["git", "init", "-q", "-b", "main"], dest)
        sh(["git", "-c", "user.name=eval", "-c", "user.email=eval@example.invalid",
            "commit", "-q", "--allow-empty", "-m", "init"], dest)
    else:
        src = start["repo"] if os.path.isabs(start["repo"]) else os.path.join(task_dir, start["repo"])
        sh(["git", "clone", "-q", src, dest])
        sh(["git", "checkout", "-q", start["ref"]], dest)
    sha = sh(["git", "-C", kit_repo, "rev-parse", "--short", ref]).strip()
    # The source skills sit in skills/ (this layout) or .agents/skills/ (kit commits before it).
    tree = sh(["git", "-C", kit_repo, "ls-tree", "--name-only", ref]).split()
    src = "skills" if "skills" in tree else ".agents"
    blob = subprocess.run(["git", "-C", kit_repo, "archive", ref, src, ".claude/agents"],
                          check=True, capture_output=True).stdout
    stage = dest + ".kit"
    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
        tar.extractall(stage, filter="tar")
    claude = os.path.join(dest, ".claude")
    os.makedirs(os.path.join(claude, "skills"))
    skills_src = os.path.join(stage, "skills") if src == "skills" else os.path.join(stage, ".agents", "skills")
    for name in sorted(os.listdir(skills_src)):
        to = os.path.join(claude, "skills", name)
        shutil.copytree(os.path.join(skills_src, name), to)
        with open(os.path.join(to, ".kit-version"), "w") as f:
            f.write(sha + "\n")
    shutil.copytree(os.path.join(stage, ".claude", "agents"), os.path.join(claude, "agents"))
    shutil.rmtree(stage)
    if patch:
        # Kit-repo paths a/skills/<x> (or a/.agents/skills/<x> before this layout) land on <dest>/.claude/skills/<x>.
        old_layout = "/.agents/skills/" in open(patch).read()
        sh(["git", "apply", "-p3" if old_layout else "-p2", "--directory=.claude/skills", patch], dest)
    os.makedirs(dest + ".factory", exist_ok=True)  # the builder's worktrees go here; claude gets it as --add-dir
    with open(os.path.join(dest, ".git", "info", "exclude"), "a") as f:
        f.write(".claude/\n")
    return sha


def job_state(repo):
    jobs = os.path.join(repo, ".factory", "jobs")
    found = []
    for name in sorted(os.listdir(jobs)) if os.path.isdir(jobs) else []:
        p = os.path.join(jobs, name, "job.json")
        if os.path.isfile(p):
            try:
                found.append((os.path.getmtime(p), name, json.load(open(p))))
            except ValueError:
                pass
    return max(found)[1:] if found else (None, {})


def claude(repo, prompt, session, timeout, model="opus"):
    args = ["claude", "-p", "--setting-sources", "project", "--model", model, "--output-format", "json",
            "--permission-mode", "acceptEdits", "--add-dir", repo + ".factory", "--allowedTools", *tools(repo),
            "--disallowedTools", *denied()]
    if session:
        args += ["--resume", session]
    args += ["--", prompt]
    out = subprocess.run(args, cwd=repo, capture_output=True, text=True, timeout=timeout)
    try:
        meta = json.loads(out.stdout)
    except ValueError:
        meta = {"is_error": True, "result": "", "stdout": out.stdout[-2000:], "stderr": out.stderr[-2000:]}
    meta.pop("credential_expires_at", None)
    return meta


def matches(until, state):
    stop = (state.get("stop") or {}).get("kind")
    return (until.get("stop_kind") and stop == until["stop_kind"]) or \
           (until.get("stage") and state.get("stage") == until["stage"])


def one_run(task, task_dir, kit_repo, ref, out, patch=None):
    os.makedirs(out, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    # The out folder's name keeps parallel runs (same task, same second) apart.
    parent, name = os.path.split(out.rstrip("/"))
    repo = os.path.join(SCRATCH, f"{os.path.basename(parent)}-{name}-{stamp}")
    sha = make_repo(task, task_dir, kit_repo, ref, repo, patch)
    answers = os.path.join(task_dir, "answers.md")
    cap_ops = task.get("max_turns_operator", 25)
    deadline = time.time() + 60 * task.get("wall_minutes", 120)
    t0, session, prompt, reason, ops, log = time.time(), None, task["prompt"], None, 0, []
    metas = []
    for turn in range(1, cap_ops + 2):
        left = deadline - time.time()
        if left <= 0:
            reason = "wall-clock cap"
            break
        try:
            meta = claude(repo, prompt, session, left)
        except subprocess.TimeoutExpired:
            reason = f"wall-clock cap during turn {turn}"
            break
        json.dump(meta, open(os.path.join(out, f"turn-{turn:02d}.json"), "w"), indent=1)
        metas.append(meta)
        session = meta.get("session_id") or session
        question = meta.get("result") or ""
        open(os.path.join(out, f"turn-{turn:02d}-factory.md"), "w").write(question)
        job_id, state = job_state(repo)
        print(f"turn {turn}: stage={state.get('stage')} stop={(state.get('stop') or {}).get('kind')} "
              f"session cost so far=${meta.get('total_cost_usd', 0):.2f} denials={len(meta.get('permission_denials') or [])}",
              flush=True)
        if meta.get("is_error"):
            reason = f"claude error on turn {turn}: {meta.get('subtype')} {meta.get('api_error_status')}"
            break
        if matches(task["until"], state):
            reason = "until"
            open(os.path.join(out, "go-page.md"), "w").write(question)
            break
        if state.get("stage") == "stopped":
            reason = "job stage stopped"
            break
        human = state.get("stage") == "needs-human" or (state.get("stop") or {}).get("kind") == "needs-human"
        if ops >= cap_ops:
            reason = "operator turn cap"
            break
        qfile = os.path.join(out, f"turn-{turn:02d}-question.md")
        open(qfile, "w").write(question)
        reply = json.loads(sh([sys.executable, os.path.join(EVAL, "sim_operator.py"),
                               "--answers", answers, "--question-file", qfile]))
        ops += 1
        log.append({"turn": turn, "needs_human": human, "question": question, **reply})
        with open(os.path.join(out, "operator.jsonl"), "a") as f:
            f.write(json.dumps(log[-1]) + "\n")
        prompt = reply["answer"]
    job_id, state = job_state(repo)
    if job_id:
        shutil.copytree(os.path.join(repo, ".factory", "jobs", job_id), os.path.join(out, "job"), dirs_exist_ok=True)
    run = {"task": task["id"], "kit_ref": ref, "kit_sha": sha, "patch": os.path.basename(patch) if patch else None,
           "reason": reason, "scratch_repo": repo,
           "job_id": job_id, "final_stage": state.get("stage"), "final_stop": state.get("stop"),
           "factory_turns": len(metas), "operator_answers": len(log),
           "reached_go": reason == "until",
           "needs_human": sum(1 for x in log if x["needs_human"]),
           # An extra stop: an answer not in answers.md, or any needs-human stop (counted once).
           "extra": sum(1 for x in log if x["tag"] == "EXTRA" or x["needs_human"]),
           # total_cost_usd is the session's running total across --resume turns: take the last, never the sum.
           "factory_cost_usd": round(([m.get("total_cost_usd", 0) for m in metas if "total_cost_usd" in m] or [0])[-1], 4),
           "operator_cost_usd": round(sum(x.get("cost_usd", 0) for x in log), 4),
           "agent_turns": sum(m.get("num_turns", 0) for m in metas),
           "permission_denials": [d for m in metas for d in (m.get("permission_denials") or [])],
           "wall_s": round(time.time() - t0)}
    json.dump(run, open(os.path.join(out, "run.json"), "w"), indent=1)
    grader = os.path.join(task_dir, "grade.py")
    if os.path.isfile(grader) and job_id:
        subprocess.run([sys.executable, grader, "--run", out], check=False)
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True, help="git ref of the kit under test")
    ap.add_argument("--task", required=True, help="task folder with task.json and answers.md")
    ap.add_argument("--out", required=True, help="run folder; each run goes to <out>/r<N>")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--kit-repo", default=KIT_REPO)
    ap.add_argument("--patch", help="arm: a diff of kit-repo paths, applied to the kit copy in the scratch repo")
    a = ap.parse_args()
    patch = os.path.abspath(a.patch) if a.patch else None
    task_dir = os.path.abspath(a.task)
    task = json.load(open(os.path.join(task_dir, "task.json")))
    for n in range(1, a.runs + 1):
        run = one_run(task, task_dir, a.kit_repo, a.kit, os.path.join(os.path.abspath(a.out), f"r{n}"), patch)
        print(json.dumps(run, indent=1))


if __name__ == "__main__":
    main()
