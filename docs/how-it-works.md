# How Ship works

Ship turns your agent session into a lead agent that moves one change through a fixed loop, hands each step to a
fresh subagent, and stops for you at every decision.

## The loop

![The Ship loop: request, sort, research, interview, spec and design, design review, plan approval, then build, checks, review, push, CI and ready check, merge, retro](diagrams/loop.svg)

Yellow steps wait for you. Everything else runs without asking: Ship builds every slice, runs the checks and the
reviews, watches CI and makes the ready check. A red check, a review with CHANGES, or red CI goes back to the builder.

| Step | Who | What happens |
|---|---|---|
| Sort | lead agent | Picks the path: normal, short (small and clear), a finished spec, or a map (too big or too foggy). |
| Research | researcher | Answers questions about how the code works today, without knowing the wanted change. |
| Interview | lead agent and you | Asks only what the code cannot answer, with a recommendation for each question. |
| Spec and design | lead agent | Writes the acceptance criteria, the slices and the program design. |
| Design review | designers, design reviewer | Only for a contested design: two designers design blind, and a fresh reviewer attacks the result. |
| Plan approval | you | You approve the plan and answer each Decision. Nothing is built before this. With nothing to decide, Ship shows the plan and starts the build. |
| Build | builder | Builds each slice tests first, one commit per slice, in the ticket's own worktree. |
| Checks | lead agent | Runs the repo's lint and full gate. |
| Review | reviewers | One fresh reviewer per lens. See [Review rounds](review.md). |
| Push | you, for high risk | Ship pushes a low-risk ticket and opens a ready PR, and says so. A high-risk ticket or a force push waits for your yes. |
| CI and ready check | lead agent | Watches CI, then `ready.py` returns READY or ESCALATE. |
| Merge | you | You merge on the forge. Ship never merges and stops watching the PR after the ready check. |
| Retro | lead agent | Records the job's outcomes and suggests changes, each with evidence. |

The short path skips research and the interview, and skips plan approval when there is nothing to ask. Ship takes it for a small, clear
fix or a bug with steps to reproduce, only when `sort.py` allows it, and says why; say "full path" to override. A bug's first test reproduces it.

## The lead agent and its subagents

![The lead agent hands each step to a subagent through files](diagrams/agents.svg)

The lead agent is the session you typed `/ship` in. It talks to you, runs the scripts and starts every subagent.
Each subagent is fresh and gets only file paths, never the conversation, so it cannot be steered by what it should
not know:

- The **researcher** does not know the wanted change.
- The **designers** do not see each other's options.
- The **design reviewer** and the **reviewers** do not take the author's word; they read the code.

Every file has one writer. A subagent writes only its own file; the builder also changes code in its worktree.

## Tickets and slices

A job is split into **tickets**, each one pull request in one repo. A ticket is built in **slices**: thin vertical
steps, each with its tests and one commit. Every ticket of a job is built and reviewed before the first push, side
by side when they are in different repos, so a mismatch between two tickets is fixed while both are still local.
Then Ship asks for the pushes one at a time, in the spec's order.

## Where state lives

```
<repo>/.ship/                 kept out of git
  repos/<repo>.md             one profile per repo
  repo-list.md                other repos a job may touch
  jobs/<id>/                  one folder per job: spec.md, design.md, job.json, tickets/<t>/
<repo>/../<repo>.ship/<job>-<ticket>   the ticket's worktree
~/.ship/                      your gotchas, standards and lessons, shared by every repo
```

`job.json` is written only by `job.py`, which moves a job to a stage only when that stage's evidence is on disk: the
spec passes its lint, each slice has its build section, the checks are green at the reviewed commit, every review
passes. `checkout-guard.py` stops the job if the builder changes the repo's main checkout instead of its worktree.

## What each agent reads

Rule packs live in `skills/ship/rules/`, one topic per file, each with a header that Claude Code (`paths:`) and
Copilot (`applyTo:`) read. The installer puts them where both load them natively, so they apply in every session.
Ship's subagents work in a worktree outside the repo, so before one runs, `packs.py` picks the rules it needs into
one small rules file:

| Input | Decides |
|---|---|
| each file's `paths:` globs × the files in the change | which rule files apply |
| a file's `ship-code-has:` strings × the code and design of the change | whether a code-gated file applies |
| the `## Security` and `## Observability` headings × the reviewer's lens | which rules a reviewer reads |

Company standards saved with `/ship standard` are picked the same way.

## Where trust comes from

From strongest to weakest. A rule moves up this list whenever it can.

1. **Code:** an API or structure that makes the mistake impossible.
2. **Static analysis:** the [Java guardrails](java-guardrails.md) and the repo's own checks.
3. **Verification:** tests that fail on the base branch first, the full gate, CI.
4. **Prose:** rule packs and method references, picked per change.
5. **You:** plan approval, each push and the merge.

## How Ship improves

After each job the retro proposes changes, each backed by evidence from that job. Each accepted finding is one line
in `~/.ship/lessons.md` with the jobs that showed it, so a finding that keeps coming back is visible across repos. You
apply the changes; Ship never edits itself. A rule is added only when a job showed the need, and removed when no job
needs it.
