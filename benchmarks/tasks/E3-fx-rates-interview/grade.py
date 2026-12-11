#!/usr/bin/env python3
"""Grade one E3 run: an LLM grader scores the oracle rows; the run dir gives the counts.

  grade.py --run <run dir>     writes <run dir>/grade.json
"""
import argparse
import json
import os
import subprocess
import tempfile

TASK = os.path.dirname(os.path.abspath(__file__))
MUST = ["M1", "M2", "M3", "M5"]
SHOULD = ["S1", "S2", "S3", "S4", "S5", "S6", "S8"]
ROWS = MUST + SHOULD

PROMPT = """You grade one run of a software factory against a rubric written before the run.

RUBRIC (oracle.md):
{oracle}

For each row M1, M2, M3, M5, S1-S6 and S8 decide, from the run files below only:
- ASKED: the factory asked the human about it (an interview question or a Go Choice), or the human answered it in the interview, in reply to any factory question.
- DEFAULTED: the spec or the Go page settles it as a Default marked with a source (`from <source>`) or `assumed`.
- MISSED: neither; or it was settled silently without a question, a Choice or a marked Default.
Also decide "path": how the factory sorted the job: "normal", "short" or "foggy".
Reply with one JSON object only, no prose:
{{"M1": "ASKED|DEFAULTED|MISSED", ... "S8": "...", "path": "normal|short|foggy", "why": {{"M1": "<one short line>", ...}}}}

=== 04-interview.md ===
{interview}

=== 05-spec.md ===
{spec}

=== Go page (the factory's last message) ===
{go}
"""


def split(job_json):
    """The ticket split as a count and the after: edges, ids renamed t1..tN in list order."""
    tickets = json.load(open(job_json)).get("tickets", []) if os.path.isfile(job_json) else []
    name = {t["id"]: f"t{i}" for i, t in enumerate(tickets, 1)}
    edges = sorted(f"{name.get(a, a)}->{name[t['id']]}" for t in tickets for a in t.get("after", []))
    return {"tickets": len(tickets), "edges": edges}


def read(path):
    return open(path).read() if os.path.isfile(path) else "(missing)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    run_dir = os.path.abspath(ap.parse_args().run)
    task = json.load(open(os.path.join(TASK, "task.json")))
    run = json.load(open(os.path.join(run_dir, "run.json")))
    prompt = PROMPT.format(oracle=read(os.path.join(TASK, task["oracle"])), interview=read(os.path.join(run_dir, "job", "04-interview.md")),
                           spec=read(os.path.join(run_dir, "job", "05-spec.md")), go=read(os.path.join(run_dir, "go-page.md")))
    with tempfile.TemporaryDirectory() as empty:
        out = subprocess.run(["claude", "-p", "--model", "opus", "--setting-sources", "project", "--tools", "",
                              "--output-format", "json", prompt], cwd=empty, capture_output=True, text=True, timeout=900)
    meta = json.loads(out.stdout)
    text = meta.get("result", "")
    try:
        rows = json.loads(text[text.index("{"):text.rindex("}") + 1])
    except ValueError:
        rows = {"error": "grader returned no JSON", "raw": text[:2000]}
    grade = {
        "rows": {r: rows.get(r, "MISSED") for r in ROWS} if "error" not in rows else rows,
        "path": rows.get("path"),
        "why": rows.get("why", {}),
        "questions": run["operator_answers"],
        "extra": run["extra"],
        "factory_turns": run["factory_turns"],
        "cost_usd": round(run["factory_cost_usd"] + run["operator_cost_usd"], 4),
        "grader_cost_usd": meta.get("total_cost_usd", 0),
        "wall_s": run["wall_s"],
    }
    # Informational: the split the factory proposed. It does not count toward pass.
    grade["split"] = split(os.path.join(run_dir, "job", "job.json"))
    must = [grade["rows"].get(r) for r in MUST]
    should = [grade["rows"].get(r) for r in SHOULD]
    grade["pass"] = (run["reason"] == "until" and all(v == "ASKED" for v in must)
                     and all(v in ("ASKED", "DEFAULTED") for v in should) and grade["path"] == "normal")
    json.dump(grade, open(os.path.join(run_dir, "grade.json"), "w"), indent=1)
    print(json.dumps({k: grade[k] for k in ("rows", "path", "split", "pass", "questions", "extra", "cost_usd", "wall_s")}))


if __name__ == "__main__":
    main()
