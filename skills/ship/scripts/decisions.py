"""Which Decisions a job has, and which approval.md answers. Shared by job.py and ready.py.

A Decision is a `spec-N` the spec names, or a `## Decision <id>` heading in a ticket's build log or a review.
Its answer is a line of its own in approval.md, `<id>: <answer>`, with text after the colon on that line, and
not a copy of the question the spec asks.
"""
import glob
import os
import re

HEADING = re.compile(r"^## Decision ([a-z]+-\d+)", re.MULTILINE)
SPEC_ID = re.compile(r"\bspec-\d+\b")


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return ""


def norm(text):
    return re.sub(r"[\s*_`]+", " ", text).strip().lower()


def questions(spec, did):
    """The text the spec writes after `<id>:` or `<id> —`, on each line that names the Decision."""
    found = re.findall(rf"\b{re.escape(did)}\b[*_`]*\s*[:—-]+[ \t]*(\S.*)$", spec, re.MULTILINE)
    return {norm(q) for q in found}


def answer(approval, spec, did):
    """The answer approval.md gives the Decision, or None."""
    for match in re.finditer(rf"^[ \t>*_`-]*{re.escape(did)}\b[*_`]*[ \t]*:[ \t]*(\S[^\n]*)$", approval, re.MULTILINE):
        text = match.group(1).strip()
        if norm(text) and norm(text) not in questions(spec, did):
            return text
    return None


def spec_ids(spec):
    return sorted(set(SPEC_ID.findall(spec)), key=lambda c: int(c.split("-")[1]))


def ticket_sources(ticket_dir):
    """The build log and every review of the ticket, where a build or review Decision is raised."""
    return [os.path.join(ticket_dir, "build.md")] + sorted(glob.glob(os.path.join(ticket_dir, "round-*", "review-*.md")))


def unanswered(job_dir, ticket_dir=None):
    """[(id, file name)] for each Decision approval.md does not answer, the spec's first."""
    spec = read(os.path.join(job_dir, "spec.md"))
    approval = read(os.path.join(job_dir, "approval.md"))
    found = [(did, "spec.md") for did in spec_ids(spec)]
    for path in ticket_sources(ticket_dir) if ticket_dir else []:
        found += [(did, os.path.basename(path)) for did in HEADING.findall(read(path)) if did not in [f[0] for f in found]]
    return [(did, name) for did, name in found if answer(approval, spec, did) is None]


def spec_entries(spec):
    """{spec-N: its text under `## Decisions`}, from the line that names it to the next one that names another."""
    entries, current, inside = {}, None, False
    for line in spec.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith("decisions")
            current = None
            continue
        if not inside:
            continue
        named = SPEC_ID.search(line)
        if named and named.group(0) not in entries:
            current = named.group(0)
            entries[current] = ""
        if current:
            entries[current] += line + "\n"
    return entries


def against_recommendation(job_dir):
    """[(id, answer, recommendation)] for each answer that picks another option than the spec recommends while
    the spec does not yet say `Decided: <answer>`: the spec was written for the recommendation, so it must change."""
    spec = read(os.path.join(job_dir, "spec.md"))
    approval = read(os.path.join(job_dir, "approval.md"))
    out = []
    for did, entry in spec_entries(spec).items():
        given = answer(approval, spec, did) or ""
        picked = re.match(r"([a-z])\b", given.strip().lower())
        recommended = re.search(r"recommend\w*\W+([a-z])\b", entry, re.IGNORECASE)
        if not picked or not recommended or picked.group(1) == recommended.group(1).lower():
            continue
        if not re.search(rf"\bDecided:\s*{picked.group(1)}\b", entry, re.IGNORECASE):
            out.append((did, picked.group(1), recommended.group(1).lower()))
    return out
