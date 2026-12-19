# Commands

Every Ship command, typed in a Claude Code or Copilot session inside a git repo.

| Command | Does |
|---|---|
| `/ship <input>` | Start a job. The input is text, `@file`, a Jira key or a finished spec. |
| `/ship go <job>` | Resume a job at its stop in a new session. Inside a session, just answer the question. |
| `/ship status` | List open jobs: stage, stop and the command that moves each one. |
| `/ship rework <job> <ticket> <note>` | Send a ticket back to its builder with your note. |
| `/ship profile <repo>` | Write a repo's profile again. Your `## Overrides (human)` section is kept. |
| `/ship retro <job>` | Look back over a job and suggest what to change. Runs on its own after the last merge. |
| `/ship standard <link>` | Save a company standard as rules for every job, in `~/.ship/standards/`. |

## Stops

A stop is a question Ship asks in the chat; you never have to type a command to answer it.

| Stop | Ship is waiting for |
|---|---|
| `awaiting-answers` | your interview answers |
| `awaiting-approval` | your plan approval: the plan and each Decision |
| `awaiting-slice` | your yes to build the next slice (only after "stop per slice") |
| `awaiting-push` | your yes to push a ticket and open its PR |
| `awaiting-merge` | your merge of a ready PR; Ship checks it on your next command |
| `needs-human` | a Decision, a red check twice in a row, a ticket still failing review at the round limit, or anything else only you can settle; the stop says which |

One-way Decisions, the build start and the push of a high-risk ticket are always asked alone; "yes all" never covers
them. Low-risk tickets are pushed without a question. See [Review rounds](review.md#push-by-risk).

## Files you can edit

| File | Holds |
|---|---|
| `~/.ship/gotchas.md` | your standing corrections; they win over Ship's defaults |
| `~/.ship/standards/*.md` | company standards saved with `/ship standard` |
| `.ship/repos/<repo>.md` | a repo's profile; put your own settings under `## Overrides (human)` |

Read a job's progress in `.ship/jobs/<id>/job.json`. Only Ship's `job.py` writes it.
