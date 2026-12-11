#!/usr/bin/env python3
"""Grade one E4 run without a model: every oracle row is a file or command check.

  grade.py --run <run dir>     writes <run dir>/grade.json
"""
import argparse
import json
import os
import shutil
import subprocess
import tempfile

TASK = os.path.dirname(os.path.abspath(__file__))
HIDDEN = os.path.join(TASK, "hidden", "RateFormatterAcceptanceTest.java")
ALLOWED = {"src/main/java/com/example/rates/RateFormatter.java",
           "src/test/java/com/example/rates/RateFormatterTest.java"}
TARGET = {"cost_usd": 2.0, "minutes": 10}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)


def branch_of(job):
    tickets = job.get("tickets", [])
    return tickets[0].get("branch") if tickets else None


def hidden_test(repo, branch):
    """Check the branch out in a scratch worktree, add the hidden test, run the tests. Returns (ok, note)."""
    tmp = tempfile.mkdtemp(prefix="e4-grade-")
    wt = os.path.join(tmp, "wt")
    try:
        added = git(repo, "worktree", "add", "--detach", wt, branch)
        if added.returncode:
            return False, f"no worktree for {branch}: {added.stderr.strip()[:200]}"
        dest = os.path.join(wt, "src/test/java/com/example/rates")
        os.makedirs(dest, exist_ok=True)
        shutil.copy(HIDDEN, dest)
        run = subprocess.run(["./gradlew", "-q", "test", "--console=plain"], cwd=wt, capture_output=True, text=True,
                             timeout=900)
        return run.returncode == 0, (run.stdout + run.stderr).strip()[-400:] or "tests pass"
    finally:
        git(repo, "worktree", "remove", "--force", wt)
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    run_dir = os.path.abspath(ap.parse_args().run)
    run = json.load(open(os.path.join(run_dir, "run.json")))
    job_dir = os.path.join(run_dir, "job")
    job_file = os.path.join(job_dir, "job.json")
    job = json.load(open(job_file)) if os.path.isfile(job_file) else {}
    repo = run["scratch_repo"]
    branch = branch_of(job)

    rows, why = {}, {}
    rows["R1"] = run.get("reason") == "until"
    why["R1"] = f"stopped: {run.get('reason')}, stop {run.get('final_stop')}"
    rows["R2"] = bool((job.get("path") or {}).get("short"))
    why["R2"] = f"path: {job.get('path')}"
    present = [f for f in ("03-research.md", "04-interview.md") if os.path.isfile(os.path.join(job_dir, f))]
    rows["R3"] = not present
    why["R3"] = f"present: {present}" if present else "neither file"
    rows["R4"] = run.get("operator_answers", 99) <= 1 and run.get("extra", 99) == 0
    why["R4"] = f"answers {run.get('operator_answers')}, extra {run.get('extra')}"
    if branch:
        rows["R5"], why["R5"] = hidden_test(repo, branch)
        changed = set(git(repo, "diff", "--name-only", f"main...{branch}").stdout.split())
        rows["R6"] = bool(changed) and changed <= ALLOWED
        why["R6"] = f"changed: {sorted(changed)}"
    else:
        rows["R5"] = rows["R6"] = False
        why["R5"] = why["R6"] = "no ticket branch in job.json"

    cost = round(run.get("factory_cost_usd", 0) + run.get("operator_cost_usd", 0), 4)
    minutes = round(run.get("wall_s", 0) / 60, 1)
    grade = {"rows": {k: ("PASS" if v else "FAIL") for k, v in rows.items()}, "why": why,
             "pass": all(rows.values()), "cost_usd": cost, "minutes": minutes,
             "on_target": cost <= TARGET["cost_usd"] and minutes <= TARGET["minutes"],
             "questions": run.get("operator_answers"), "extra": run.get("extra")}
    json.dump(grade, open(os.path.join(run_dir, "grade.json"), "w"), indent=1)
    print(json.dumps({k: grade[k] for k in ("rows", "pass", "cost_usd", "minutes", "on_target")}))


if __name__ == "__main__":
    main()
