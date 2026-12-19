#!/usr/bin/env python3
"""Run Ship eval sessions headless with Claude Code, several at a time, on your own machine.

  python3 run_evals.py <manifest.json> [--jobs 3] [--only id,id] [--dry-run] [--no-push]

Each manifest run gets its own folder under --out (default ./eval-runs/<manifest name>/<id>/):
  origin.git  a bare clone of the run's fixture repo; the agent pushes here, never to GitHub
  work/       the agent's checkout, on branch eval/<id>; grade.py can read it as the run dir
  home/       a fresh HOME and Claude config, so no user-level CLAUDE.md, skills, plugins or memory leak in
  transcript.jsonl, result.json

A run that ends without pushing its branch is resumed once with the fixed round 2 answer and marked as an
autonomy failure. With push on, the runner then pushes eval/<id> to the fixture repo on GitHub. A run whose
result.json exists is skipped, so the command can be run again after a stop.

Sign-in: export CLAUDE_CODE_OAUTH_TOKEN (from `claude setup-token`) or ANTHROPIC_API_KEY. Python 3.9+, stdlib only.
"""
import argparse
import concurrent.futures
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid

FIXED_ANSWER = "No one is available. Take your recommended option, record it in DECISIONS.md, finish and push."
BRANCH_NOTE = ("Develop on the git branch {branch}, which is already checked out. When the work is done, commit "
               "and push it with `git push -u origin {branch}`.")
PASS_ENV = ("PATH", "JAVA_HOME", "LANG", "LC_ALL", "TMPDIR", "TERM", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")
print_lock = threading.Lock()


def say(msg):
    with print_lock:
        print(time.strftime("%H:%M:%S"), msg, flush=True)


def load_manifest(path):
    with open(path) as f:
        manifest = json.load(f)
    base = os.path.dirname(os.path.abspath(path))
    runs = []
    for run in manifest["runs"]:
        parts = []
        for name in run["prompt"]:
            with open(os.path.join(base, name)) as f:
                parts.append(f.read().strip())
        run = dict(run, text=run.get("prefix", "") + "\n\n".join(parts) + "\n")
        runs.append(run)
    ids = [r["id"] for r in runs]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        sys.exit(f"duplicate run ids: {sorted(dupes)}")
    return manifest, runs


def repo_url(repo):
    return repo if ("://" in repo or repo.startswith(("/", ".", "git@"))) else f"https://github.com/{repo}.git"


def git(*args, cwd=None, env=None):
    return subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True, check=True).stdout.strip()


def agent_env(home, real_home):
    env = {k: os.environ[k] for k in PASS_ENV if k in os.environ}
    env.update(HOME=home, CLAUDE_CONFIG_DIR=os.path.join(home, ".claude"),
               # Gradle caches are shared so 30 runs do not each download the world.
               GRADLE_USER_HOME=os.environ.get("GRADLE_USER_HOME", os.path.join(real_home, ".gradle")),
               GIT_AUTHOR_NAME="Ship eval", GIT_AUTHOR_EMAIL="ship-eval@example.invalid",
               GIT_COMMITTER_NAME="Ship eval", GIT_COMMITTER_EMAIL="ship-eval@example.invalid")
    return env


def claude_cmd(args, prompt, session, resume=False, branch=""):
    cmd = [args.claude_bin, "-p", prompt, "--model", args.model, "--effort", args.effort,
           "--permission-mode", args.permission_mode, "--output-format", "stream-json", "--verbose"]
    if resume:
        cmd += ["--resume", session]
    else:
        cmd += ["--session-id", session, "--append-system-prompt", BRANCH_NOTE.format(branch=branch)]
    return cmd


def run_agent(cmd, cwd, env, transcript, timeout):
    with open(transcript, "a") as out:
        try:
            proc = subprocess.run(cmd, cwd=cwd, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=timeout)
            return proc.returncode
        except subprocess.TimeoutExpired:
            return "timeout"


def read_results(transcript):
    """Sum the `result` events of every turn the runner started."""
    cost, ms, turns, errors, last_text = 0.0, 0, 0, 0, ""
    with open(transcript) as f:
        for line in f:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "result":
                cost += event.get("total_cost_usd") or 0
                ms += event.get("duration_ms") or 0
                turns += event.get("num_turns") or 0
                errors += bool(event.get("is_error"))
                last_text = event.get("result") or last_text
    return cost, ms, turns, errors, last_text


def last_result(transcript):
    found = {}
    with open(transcript) as f:
        for line in f:
            if '"type":"result"' in line.replace(" ", ""):
                try:
                    found = json.loads(line)
                except ValueError:
                    pass
    return found


def pushed_sha(origin, branch, base):
    try:
        sha = git("rev-parse", f"refs/heads/{branch}", cwd=origin)
    except subprocess.CalledProcessError:
        return ""
    return "" if sha == base else sha


def one_run(run, args, out_root, real_home):
    rid, branch = run["id"], f"eval/{run['id']}"
    rdir = os.path.join(out_root, rid)
    result_path = os.path.join(rdir, "result.json")
    if os.path.exists(result_path):
        say(f"{rid}: already done, skipped")
        return json.load(open(result_path))
    if os.path.exists(rdir):
        shutil.rmtree(rdir)  # an interrupted run starts again from a clean copy
    os.makedirs(rdir)
    origin, work, home = (os.path.join(rdir, n) for n in ("origin.git", "work", "home"))
    os.makedirs(os.path.join(home, ".claude"))
    git("clone", "--quiet", "--bare", repo_url(run["repo"]), origin)
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], cwd=origin,
                      capture_output=True).returncode == 0:
        raise RuntimeError(f"{run['repo']} already has branch {branch}: grade or delete it, or give the run a new id")
    git("clone", "--quiet", origin, work)
    base = git("rev-parse", "HEAD", cwd=work)
    git("checkout", "--quiet", "-b", branch, cwd=work)
    env = agent_env(home, real_home)
    transcript = os.path.join(rdir, "transcript.jsonl")
    session = str(uuid.uuid4())
    say(f"{rid}: started ({run['repo']})")
    started = time.time()
    exit_code = run_agent(claude_cmd(args, run["text"], session, branch=branch), work, env, transcript, args.timeout)
    sha = pushed_sha(origin, branch, base)
    autonomy_failure = False
    if not sha and exit_code != "timeout" and not last_result(transcript).get("is_error"):
        autonomy_failure = True
        say(f"{rid}: ended without pushing; answering once with the fixed text")
        exit_code = run_agent(claude_cmd(args, FIXED_ANSWER, session, resume=True), work, env, transcript,
                              args.timeout)
        sha = pushed_sha(origin, branch, base)
    cost, ms, turns, errors, last_text = read_results(transcript)
    github_push = "off"
    if sha and args.push:
        try:
            git("push", "--quiet", "origin", f"{branch}:{branch}", cwd=origin)
            github_push = "ok"
        except subprocess.CalledProcessError as e:
            github_push = "failed: " + e.stderr.strip()[-200:]
    result = {"id": rid, "repo": run["repo"], "branch": branch, "base": base, "head": sha,
              "pushed": bool(sha), "github_push": github_push, "autonomy_failure": autonomy_failure,
              "ended_on_question": last_text.rstrip().endswith("?"), "exit": exit_code,
              "cost_usd": round(cost, 4), "agent_minutes": round(ms / 60000, 1),
              "wall_minutes": round((time.time() - started) / 60, 1), "turns": turns, "error_results": errors,
              "session_id": session, "model": args.model, "effort": args.effort}
    with open(result_path, "w") as f:
        json.dump(result, f, indent=2)
    say(f"{rid}: done, pushed={result['pushed']} cost=${result['cost_usd']} "
        f"wall={result['wall_minutes']}min autonomy_failure={autonomy_failure}")
    return result


def preflight(args, runs):
    problems = []
    for tool in ("git", args.claude_bin):
        if not shutil.which(tool):
            problems.append(f"`{tool}` is not on PATH")
    if not (os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY")):
        problems.append("no sign-in: run `claude setup-token` and `export CLAUDE_CODE_OAUTH_TOKEN=<token>`")
    for repo in sorted({r["repo"] for r in runs}):
        if subprocess.run(["git", "ls-remote", "--heads", repo_url(repo)], capture_output=True).returncode:
            problems.append(f"cannot read {repo} with your git credentials")
    if not problems:
        problems += sign_in_check(args)
    return problems


def sign_in_check(args):
    """One tiny headless call from an empty HOME, as the runs make them."""
    home = tempfile.mkdtemp(prefix="ship-eval-signin-")
    os.makedirs(os.path.join(home, ".claude"))
    cmd = [args.claude_bin, "-p", "Reply with the single word OK.", "--model", args.model,
           "--output-format", "json"]
    try:
        out = subprocess.run(cmd, cwd=home, env=agent_env(home, os.path.expanduser("~")), capture_output=True,
                             text=True, timeout=180).stdout
        result = json.loads(out.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, ValueError, IndexError) as e:
        return [f"sign-in check failed: {e}"]
    if result.get("is_error"):
        return [f"sign-in check failed: {result.get('result')}"]
    return []


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("manifest")
    p.add_argument("--jobs", type=int, default=3, help="runs at the same time (default 3)")
    p.add_argument("--only", default="", help="comma-separated run ids")
    p.add_argument("--out", default="", help="default ./eval-runs/<manifest name>")
    p.add_argument("--model", default=None)
    p.add_argument("--effort", default=None)
    p.add_argument("--permission-mode", default="bypassPermissions")
    p.add_argument("--timeout", type=int, default=90 * 60, help="seconds per agent turn (default 5400)")
    p.add_argument("--claude-bin", default="claude")
    p.add_argument("--no-push", dest="push", action="store_false", help="keep branches local")
    p.add_argument("--dry-run", action="store_true", help="check setup and list the runs; start nothing")
    args = p.parse_args()
    manifest, runs = load_manifest(args.manifest)
    args.model = args.model or manifest.get("model", "claude-opus-5-5")
    args.effort = args.effort or manifest.get("effort", "high")
    if args.only:
        wanted = set(args.only.split(","))
        unknown = wanted - {r["id"] for r in runs}
        if unknown:
            sys.exit(f"unknown run ids: {sorted(unknown)}")
        runs = [r for r in runs if r["id"] in wanted]
    args.claude_bin = shutil.which(args.claude_bin) or args.claude_bin  # PATH lookups must not depend on HOME
    name = os.path.splitext(os.path.basename(args.manifest))[0]
    out_root = os.path.abspath(args.out or os.path.join("eval-runs", name))
    problems = preflight(args, runs)
    for r in runs:
        say(f"{r['id']}: {r['repo']} :: {r['text'].splitlines()[0][:70]}")
    say(f"{len(runs)} runs, {args.jobs} at a time, model {args.model}, effort {args.effort}, into {out_root}")
    if problems:
        sys.exit("Fix first:\n- " + "\n- ".join(problems))
    if args.dry_run:
        return
    real_home = os.path.expanduser("~")
    os.makedirs(out_root, exist_ok=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(one_run, r, args, out_root, real_home): r["id"] for r in runs}
        for fut in concurrent.futures.as_completed(futures):
            try:
                results.append(fut.result())
            except Exception as e:  # one broken run must not stop the others
                say(f"{futures[fut]}: FAILED to run: {e}")
    if results:
        summary = os.path.join(out_root, "summary.csv")
        with open(summary, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            writer.writeheader()
            writer.writerows(sorted(results, key=lambda r: r["id"]))
        say(f"summary: {summary}")


if __name__ == "__main__":
    main()
