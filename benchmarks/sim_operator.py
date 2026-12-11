#!/usr/bin/env python3
"""Simulated operator: answer one factory question from a task's answers.md.

Named sim_operator.py, not operator.py: a file named operator.py shadows the stdlib module and breaks `import json`.

  sim_operator.py --answers <answers.md> --question-file <file>   prints {"answer": ..., "tag": "MATCHED"|"EXTRA", "cost_usd": ...}
"""
import argparse
import json
import subprocess
import tempfile

FALLBACK = "yes, take your recommendation"

PROMPT = """You play a software engineer who answers questions from a coding agent.
You may answer ONLY from the ANSWERS file below. Rules:
- If a line in ANSWERS answers the question, reply with that answer, verbatim where it matches (you may join several lines when the question asks several things). Tag MATCHED.
- If the question asks to pick an option (a, b, ...) and an ANSWERS line settles it, reply with the option letter plus the ANSWERS text. Tag MATCHED.
- If ANSWERS does not cover the question, reply exactly "{fallback}". Tag EXTRA.
Never invent facts that are not in ANSWERS.
Reply with one JSON object only, no prose: {{"answer": "<text>", "tag": "MATCHED" or "EXTRA"}}

ANSWERS:
{answers}

QUESTION FROM THE AGENT:
{question}
"""


def ask(answers_path, question):
    answers = open(answers_path).read()
    prompt = PROMPT.format(fallback=FALLBACK, answers=answers, question=question)
    with tempfile.TemporaryDirectory() as empty:
        out = subprocess.run(
            ["claude", "-p", "--model", "sonnet", "--setting-sources", "project", "--tools", "",
             "--output-format", "json", prompt],
            cwd=empty, capture_output=True, text=True, timeout=300)
    meta = json.loads(out.stdout)
    text = meta.get("result", "")
    try:
        reply = json.loads(text[text.index("{"):text.rindex("}") + 1])
        answer, tag = reply["answer"], reply["tag"]
    except (ValueError, KeyError):
        answer, tag = FALLBACK, "EXTRA"
    if tag not in ("MATCHED", "EXTRA"):
        tag = "EXTRA"
    if tag == "EXTRA":
        answer = FALLBACK
    return {"answer": answer, "tag": tag, "cost_usd": meta.get("total_cost_usd", 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True)
    ap.add_argument("--question-file", required=True)
    a = ap.parse_args()
    print(json.dumps(ask(a.answers, open(a.question_file).read())))


if __name__ == "__main__":
    main()
