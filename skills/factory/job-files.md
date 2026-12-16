# Job files

Every job file lives in `HOME/.factory/`, which `JOB init` keeps out of git (`.git/info/exclude`), so no job file is ever committed. Another repo in a multi-repo job gets only a worktree and a PR.

```
HOME/.factory/
  repos/<repo>.md            repo profile, written by the orchestrator (references/profile.md)
  jobs/<id>/
    job.json                 state, written only by scripts/job.py
    01-feature.md            the input, verbatim, + ## Sources
    02-questions.md          research questions (normal path only)
    03-research.md           researcher
    04-interview.md          the interview's answers + ## Path
    05-spec.md               orchestrator: behaviour, ACs with Given/When/Then, Choices, Defaults, Seams, Tickets
    06-design.md             orchestrator: rejected shape, contracts, file tree, call tree, signatures, slices
                             (scripts/spec-lint.py checks the format of both)
    designs/                 a contested design only: brief.md (orchestrator) and option-N.md (designer, one per option)
    07-gate.md               spec-reviewer: its advice on a contested design, written once
    08-go.md                 the human's answers at Go (none on a short path with nothing to ask)
    tickets/<t>/             one folder per ticket: t1, t2 …
      09-build.md            builder: one section per slice and per round
      checks-N.md            full gate before round N (scripts/run-checks.sh)
      rules.md               stack rules for the builder (scripts/packs.py)
      checkout.json          the main checkout before a builder turn (scripts/job.py, with checkout-guard.py)
      round-N/review-<lens>.md (reviewer, one per lens) · fixes.md (orchestrator: the CHANGES items to fix, merged by root cause) · rules-<lens>.md (scripts/packs.py)
      rework.md              human notes (/factory rework)
      pr.md                  the PR body
      ci-N.md                a red pipeline's failed jobs and log tail
      10-decision.md         scripts/ready.py: READY or ESCALATE
    11-retro.md              orchestrator: what to change in the kit, the repo or the human's gotchas, after the job
```

A job with one ticket still uses `tickets/t1/`.

## job.json

```json
{ "id": "003-retry-queue", "title": "Retry failed exports", "stage": "tickets",
  "stop": {"kind": "awaiting-push", "text": "t1 built in 3 slices; push factory/003-retry-queue-t1?"},
  "path": {"from": "ticket", "short": false, "bug": true, "prototype": false, "split": true},
  "choices": [{"id": "spec-1", "text": "Retry limit", "options": {"a": "3", "b": "5"}, "recommended": "a", "answer": "a"}],
  "gate": ["CHANGES"],
  "repos": ["export-func", "export-infra"],
  "tickets": [ { "id": "t1", "repo": "export-infra", "after": [], "title": "Dead-letter queue",
      "branch": "factory/003-retry-queue-t1", "worktree": "/abs/export-infra.factory/003-retry-queue-t1",
      "stage": "build", "slice": 1, "slices": 2,
      "round": 0, "roundLimit": 2, "checks": ["GREEN"],
      "rounds": [{"n": 1, "reviews": {"code": "PASS", "security": "PASS", "observability": "pending", "run": "pending"}}],
      "ci": [{"n": 1, "sha": "abc123", "result": "red"}],
      "pr": {"number": 412, "url": "https://…", "state": "open"},
      "decision": null } ],
  "updated": "2026-12-07T09:00:00Z" }
```

## Stages

Job `stage`: `queued` → `research` → `interview` → `spec` → `gate` → `go` → `tickets` → `done`, or `stopped` (sent to /wayfinder) or `needs-human`.

Ticket `stage`: `waiting` (an `after:` ticket is not merged) → `build` → `checks` → `review` → `passed` (its round is all PASS; it waits for the tickets built with it) → `pushed` (its PR is open) → `ready` → `merged`, or `needs-human`. A fix round, a rework and a CI fix go back to `build`.

`JOB to` sets a stage only when its evidence is on disk, and runs `spec-lint.py` and `checkout-guard.py` itself. Run `JOB` with no arguments to see each stage's evidence.

`stop` is set whenever the factory waits for the human, and cleared when it moves on. Kinds: `awaiting-answers`, `awaiting-go`, `awaiting-slice`, `awaiting-push`, `needs-human`. Its `text` says in one line what the human does next.
