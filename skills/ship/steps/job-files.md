# Job files

Every job file lives in `HOME_REPO/.ship/`, which `JOB init` keeps out of git (`.git/info/exclude`), so no job file is ever committed. Another repo in a multi-repo job gets only a worktree and a PR.

```
HOME_REPO/.ship/
  repos/<repo>.md        repo profile, written by the lead agent (methods/profile.md)
  repo-list.md           the other repos a job may touch (multi-repo.md)
  jobs/<id>/
    job.json             state, written only by scripts/job.py
    job.json.lock        held by scripts/job.py while it writes, so two writers never lose an update
    request.md           the input, verbatim, + ## Sources
    questions.md         research questions (normal path only)
    research.md          researcher
    interview.md         the interview's answers + ## Path
    map.md               a map job only: destination, decisions, open questions, route (mapping.md)
    spec.md              lead agent: behaviour, ACs with Given/When/Then, Decisions, Defaults, Seams, Tickets
    design.md            lead agent: rejected shape, contracts, file tree, call tree, signatures, slices
                         (scripts/spec-lint.py checks the format of both)
    rules-<repo>.md      stack rules for the spec and the design (scripts/packs.py)
    designs/             a contested design only: brief.md (lead agent) and option-N.md (designer, one per option)
    design-review.md     design-reviewer: its advice on a contested design, written once
    approval.md          the human's answers at plan approval (none on a short path with nothing to ask)
    retro.md             lead agent: what to change in the kit, the repo or the human's gotchas, after the job
    tickets/<t>/         one folder per ticket: t1, t2 …
      build.md           builder: one section per slice and per round
      checks-N.md        one run of the full gate, numbered per run (scripts/run-checks.sh)
      rules.md           stack rules for the builder (scripts/packs.py)
      checkout.json      the main checkout before a builder turn, until the checks (scripts/job.py)
      checked.json       the main checkout as the last checks left it, until the next builder turn (scripts/job.py)
      accepted-gates.txt loosened gates the human approved (scripts/gate-diff.py --accept-into)
      round-N/           review-<lens>.md (reviewer, one per lens) · fixes.md (lead agent: the CHANGES items to fix, merged by root cause, each tagged with its lens) · rules-<lens>.md (scripts/packs.py)
      rework.md          human notes (/ship rework)
      pr.md              the PR body
      ci-N.md            a red pipeline's failed jobs and log tail
```

A job with one ticket still uses `tickets/t1/`.

## job.json

It holds only what no job file says. A verdict, a checks result or an answer is read from its file.

```json
{ "id": "003-retry-queue", "title": "Retry failed exports", "stage": "tickets",
  "stop": {"kind": "awaiting-push", "text": "t1 built in 2 slices; push ship/003-retry-queue-t1?"},
  "path": {"short": false},
  "repos": ["export-func", "export-infra"],
  "tickets": [ { "id": "t1", "repo": "export-infra", "title": "Dead-letter queue", "after": [], "slices": 2,
      "branch": "ship/003-retry-queue-t1", "worktree": "/abs/export-infra.ship/003-retry-queue-t1",
      "base": "origin/main", "stage": "passed",
      "round": 1, "roundLimit": 2, "lenses": ["code", "security", "observability"],
      "pr": {"number": 412, "url": "https://…"} } ],
  "updated": "2026-12-07T09:00:00Z" }
```

## Stages

Job `stage`: `queued` → `research` → `interview` → `spec` → `design-review` → `approval` → `tickets` → `done`, or `stopped` (the human stopped it) or `needs-human`. A job with `path.end` (`research`, `design`, `prototype` or `map`) is `done` at that step, with no ticket.

Ticket `stage`: `waiting` (an `after:` ticket is not merged) → `build` → `checks` → `review` → `passed` (its round is all PASS; it waits for the tickets built with it) → `pushed` (its PR is open) → `ready` → `merged`, or `needs-human`. A fix round, a rework and a CI fix go back to `build`.

`JOB to` sets a stage only when its evidence is on disk, and runs `spec-lint.py` and `checkout-guard.py` itself. `JOB check <ticket> pushed` runs the push gate before `git push`. Run `JOB` with no arguments to see each stage's evidence.

`stop` is set whenever Ship waits for the human, and cleared when it moves on. Kinds: `awaiting-answers`, `awaiting-approval`, `awaiting-slice`, `awaiting-push`, `awaiting-merge`, `needs-human`. Its `text` says in one line what the human does next.
