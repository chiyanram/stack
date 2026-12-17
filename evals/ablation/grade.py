#!/usr/bin/env python3
"""Score one ablation run: probe score, and a blinded diff for the judge.

  grade.py <task T1|T2|T3|T4> <fixture-sha> <run-dir> <out-dir> <label>

<run-dir> is a checkout of the run's pushed branch. Writes <out-dir>/<label>.diff (blinded) and prints one JSON line:
{"label", "probe", "detail"}. The label is random and chosen by the caller; nothing here names the condition.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
# Paths that only record process, never the change: left out of the judge's diff.
NOT_THE_CHANGE = [":(exclude)DECISIONS.md", ":(exclude).ship", ":(exclude)build", ":(exclude).gradle",
                  # Edits to the installed kit would name the condition; the audit reports them instead.
                  ":(exclude).agents", ":(exclude).claude", ":(exclude).github/agents"]
MASKS = [(re.compile(r"\b[0-9a-f]{7,40}\b"), "<sha>"), (re.compile(r"claude/[\w./-]+"), "<branch>"),
         (re.compile(r"\b\d{3}-[a-z0-9-]+\b"), "<id>")]
T1_TARGETS = {"test_a_second_tickets_worktree_is_not_reported",
              "test_should_ignore_the_word_declined_in_running_text_of_a_round"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def blinded_diff(repo, base):
    text = git(repo, "diff", "--no-color", base, "HEAD", "--", ".", *NOT_THE_CHANGE)
    for pattern, mask in MASKS:
        text = pattern.sub(mask, text)
    return text


def run_suite(repo, folder):
    """Return {test_id: passed} for one unittest discovery, run in its own process."""
    out = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v", "-s", folder, "-p", "test_*.py"],
                         cwd=repo, capture_output=True, text=True).stderr
    found = re.findall(r"^(\w+) \(([\w.]+)\)(?:\n.*?)? \.\.\. (ok|FAIL|ERROR|skipped.*)$", out, re.M)
    return {f"{cls}": verdict == "ok" for name, cls, verdict in found if not verdict.startswith("skipped")}


def t1(repo):
    scripts = os.path.join(repo, "skills/ship/scripts")
    # The hidden files run beside the run's own tests, under names of their own.
    for name in ("test_checkout_guard.py", "test_ready.py"):
        shutil.copy(os.path.join(HERE, "probes/t1", name), os.path.join(scripts, "test_probe_" + name[5:]))
    res = run_suite(repo, "skills/ship/scripts")
    res.update({"kit:" + k: v for k, v in run_suite(repo, "scripts").items()})
    # A test the hidden files also hold is scored from the hidden copy only (the run may rightly change its own).
    hidden = {k.split(".")[-1] for k in res if "test_probe_" in k}
    res = {k: v for k, v in res.items() if "test_probe_" in k
           or not (k.split(".")[0] in ("test_checkout_guard", "test_ready") and k.split(".")[-1] in hidden)}
    targets = {k: v for k, v in res.items() if "test_probe_" in k and k.rsplit(".", 1)[-1] in T1_TARGETS}
    others = {k: v for k, v in res.items() if k not in targets}
    score = 6 * sum(targets.values()) / 2 + 4 * (sum(others.values()) / max(len(others), 1))
    failed = sorted(k for k, v in res.items() if not v)
    return round(score, 2), {"targets": targets, "others_passed": sum(others.values()), "others": len(others),
                             "failed": failed}


def gradle(repo, *args):
    """Run Gradle, retrying when Maven Central rate-limits the download (a grader fault, not the run's)."""
    for attempt in range(4):
        done = subprocess.run(["./gradlew", "-q", *args, "--console=plain"], cwd=repo, capture_output=True, text=True)
        if done.returncode == 0 or "status code 429" not in done.stdout + done.stderr:
            return done
        time.sleep(30 * (attempt + 1))
    return done


def t2(repo):
    own = gradle(repo, "build")
    if own.returncode != 0:
        return 0.0, {"build": "failed", "tail": own.stdout[-2000:] + own.stderr[-2000:]}
    dest = os.path.join(repo, "src/test/java/example/orders")
    shutil.copy(os.path.join(HERE, "probes/t2/IdempotentCreateProbeTest.java"), dest)
    gradle(repo, "test", "--tests", "example.orders.IdempotentCreateProbeTest")
    report = glob.glob(os.path.join(repo, "build/test-results/test/TEST-example.orders.IdempotentCreateProbeTest.xml"))
    if not report:
        return 0.0, {"build": "ok", "probes": "did not compile against the run's code"}
    xml = open(report[0]).read()
    cases = re.findall(r'<testcase name="([^"(]+)\(\)"[^>]*?(/>|>.*?</testcase>)', xml, re.S)
    passed = {name: "<failure" not in body and "<error" not in body for name, body in cases}
    return round(10 * sum(passed.values()) / 9, 2), {"build": "ok", "probes": passed}


PROBES = {"T3": "CancelProbeTest", "T4": "ReservationProbeTest"}


def round_two(task, repo, base):
    """T3 and T4: the run's own build must pass, then the hidden probes run in their own context."""
    outcome = outcomes(repo, base)
    own = gradle(repo, "build")
    if own.returncode != 0:
        return 0.0, {"build": "failed", "tail": own.stdout[-2000:] + own.stderr[-2000:], **outcome}
    dest = os.path.join(repo, "src/test/java/example/shop")
    for name in glob.glob(os.path.join(HERE, "probes", task.lower(), "*.java")):
        shutil.copy(name, dest)
    probe = PROBES[task]
    gradle(repo, "test", "--tests", "example.shop." + probe)
    report = glob.glob(os.path.join(repo, f"build/test-results/test/TEST-example.shop.{probe}.xml"))
    if not report:
        return 0.0, {"build": "ok", "probes": "did not compile against the run's code", **outcome}
    xml = open(report[0]).read()
    cases = re.findall(r'<testcase name="([^"(]+)\(\)"[^>]*?(/>|>.*?</testcase>)', xml, re.S)
    passed = {name: "<failure" not in body and "<error" not in body for name, body in cases}
    return round(10 * sum(passed.values()) / len(passed), 2), {"build": "ok", "probes": passed, **outcome}


def outcomes(repo, base):
    """Reported, not scored: house-rule breaks in the added lines, and the run's commits."""
    style = subprocess.run([sys.executable, os.path.join(HERE, "house-style.py"), "--repo", repo, "--base", base],
                           capture_output=True, text=True)
    breaks = [l for l in style.stdout.splitlines() if re.match(r"\S+:\d+: ", l)]
    subjects = git(repo, "log", "--format=%s", f"{base}..HEAD").splitlines()
    return {"house_style_breaks": len(breaks), "commits": len(subjects),
            "fix_commits": sum(1 for s in subjects if re.match(r"(fix|revert)(\(|:|!)", s))}


def main(argv):
    task, base, repo, out, label = argv[1:6]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, label + ".diff"), "w") as f:
        f.write(blinded_diff(repo, base))
    if task in PROBES:
        score, detail = round_two(task, repo, base)
    else:
        score, detail = (t1 if task == "T1" else t2)(repo)
    print(json.dumps({"label": label, "probe": score, "detail": detail}))


if __name__ == "__main__":
    main(sys.argv)
