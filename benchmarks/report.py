#!/usr/bin/env python3
"""Print one table row per task x kit ref x run, from the run dirs under <root>.

  report.py <root>     finds every run.json below <root>
"""
import json
import os
import sys


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    rows = []
    for dirpath, _, files in os.walk(root):
        if "run.json" not in files:
            continue
        run = json.load(open(os.path.join(dirpath, "run.json")))
        g = os.path.join(dirpath, "grade.json")
        grade = json.load(open(g)) if os.path.isfile(g) else {}
        oracle = grade.get("rows", {})
        # One letter per oracle row, M rows then S rows, in the task's order: A asked, D defaulted, M missed.
        if not oracle or "error" in oracle:
            letters = "-"
        elif any(k.startswith(("M", "S")) for k in oracle):
            letters = "".join((v or "-")[0] for k, v in oracle.items() if k.startswith("M")) + " " + \
                      "".join((v or "-")[0] for k, v in oracle.items() if k.startswith("S"))
        else:  # a task graded by checks: one letter per row, P pass or F fail
            letters = "".join((v or "-")[0] for v in oracle.values())
        sp = grade.get("split")
        split = f"{sp['tickets']}t {','.join(sp['edges']) or 'no edges'}" if sp else "-"
        rows.append([run["task"], run["kit_sha"], (run.get("patch") or "baseline").split("-")[0],
                     os.path.basename(dirpath),
                     {True: "yes", False: "no"}.get(grade.get("pass"), "-"),
                     f"{run['factory_cost_usd'] + run['operator_cost_usd']:.2f}",
                     f"{run['wall_s'] / 60:.0f}m",
                     str(run["operator_answers"]), str(run["extra"]),
                     {True: "yes", False: "no"}.get(run.get("reached_go", run["reason"] == "until")),
                     str(len(run["permission_denials"])), letters, split, run["reason"] or "-"])
    head = ["task", "kit", "arm", "run", "pass", "cost $", "wall", "questions", "extra", "go", "denials",
            "rows", "split", "stopped"]
    rows.sort()
    widths = [max(len(r[i]) for r in rows + [head]) for i in range(len(head))]
    for r in [head] + rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)))


if __name__ == "__main__":
    main()
