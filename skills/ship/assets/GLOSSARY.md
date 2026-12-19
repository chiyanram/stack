# Glossary

The words Ship uses, grouped by what they name. Each entry lists the words to avoid for the same idea.

## Ship and its agents

**Ship**: The kit: the `/ship` skill, its subagents, scripts and references, installed once per user or per project.
_Avoid_: factory (its old name)

**Lead agent**: The agent session (Claude Code or Copilot) that runs `/ship`. It talks to the human, starts every
subagent, and is the only writer of job state. _Avoid_: orchestrator, controller, manager

**Subagent**: A fresh agent the lead agent starts for one step, with only file paths as input: the researcher,
designer, design reviewer, builder or reviewer. _Avoid_: role agent, worker

**Reviewer**: A subagent that judges a Ticket's build through one Lens and gives one Verdict per Round.

**Designer**: A subagent that designs one option of a Contested design under one constraint, blind to the others.

**Lens**: The one concern a Reviewer judges: code, security, observability or run. The run lens starts the service
and tries each Slice's manual step; the builder never proves its own work. _Avoid_: persona, perspective

## Work

**Request**: The input for one change: text, a file, a Jira issue, a line of a Map's route, or a finished spec.
_Avoid_: feature, item, task

**Job**: One run of one Request through the loop, with an id such as `003-rate-limiting`. _Avoid_: task, workflow

**Ticket**: One part of a Job that ships on its own in one Work repo, with its own branch, review rounds, pull
request and merge. _Avoid_: sub-task, story, child job

**Slice**: One vertical, testable step inside a Ticket, with the files it changes and its check, built as one
commit. _Avoid_: phase, layer

**Round**: One review pass of one Ticket, numbered from 1. _Avoid_: iteration, cycle

**Path**: The route a Job takes: normal, short, bug, prototype first, split into Tickets, or charted as a Map.
_Avoid_: lane

**Short path**: The path of a small, clear Job, or of a bug with steps to reproduce: no Research, no Interview, and no plan approval when nothing is to be asked.
The lead agent takes it when `sort.py` allows it and says why; the human can ask for the full path. _Avoid_: oneshot

**End**: Where a Job stops short of a merged change: research, design, prototype or Map. _Avoid_: mode, job type

**Map**: The plan for an input too big or too foggy for one Job. It settles one open question per session, builds
nothing, and ends with a route of Jobs. _Avoid_: roadmap, epic, backlog

**Claim**: The mark that a Request has a Job, so no second session starts the same work. _Avoid_: lock

## Decisions and stops

**Stop**: A point where Ship waits for the human: answers, plan approval, the next Slice, a push, or needs-human.
_Avoid_: pause, checkpoint

**Decision**: A question only the human may settle: added scope, changed behaviour, an accepted risk, a One-way step,
or a pick between real options. _Avoid_: Choice (its old name), open question

**Default**: A spec item that follows the repo's conventions or the Research, and needs no human.
_Avoid_: assumption

**One-way**: A change a revert does not undo. It is a Decision at plan approval and the last Slice. _Avoid_: irreversible

**Plan approval**: The human's approval of a Job's spec and design, which lets the build start. _Avoid_: Go (its old name), sign-off

**Verdict**: A Reviewer's result for one Round: PASS or CHANGES.

**Ready check**: The check after CI (`scripts/ready.py`) that returns READY or ESCALATE for one Ticket. It can stop a
Ticket; only the human merges it. _Avoid_: approval

**Risk**: A Ticket's push risk: low when its final diff is tiny, it is two-way, and it raised no Decision; high
otherwise. Low-risk Tickets are pushed without a question.

## Before the build

**Research**: Facts about the Work repos' code today, gathered without knowing the Request. _Avoid_: discovery

**Interview**: The lead agent's questions to the human after Research, about what the code cannot answer.
_Avoid_: grill, clarification

**Program design**: The planned contracts, file tree, call tree and signatures of a Job, which the human approves
at plan approval and the build follows. _Avoid_: technical design, low-level design

**Contested**: A design with a One-way item, a new module boundary, or two shapes the Interview could not choose
between, or one the human asks to see designed twice. Two Designers design it, and the design review attacks it.
_Avoid_: risky, complex

**Design review**: The attack on a Contested design and its spec by a fresh subagent, before plan approval. Its findings are advice.
_Avoid_: spec gate (its old name), spec review

## Places

**Home repo**: The repo the session runs in. Its `.ship/` folder, kept out of git, holds the Repo profiles, the list
of other repos and every Job's files.

**Work repo**: A repo where Ship builds a Ticket: the Home repo, or another repo a Job touches. _Avoid_: target repo

**Worktree**: The separate checkout of one Ticket's branch, in `<repo>.ship/` beside the repo, where the builder and
the Reviewers work.

**Repo profile**: The facts about one Work repo (checks, MUSTs, layout, pointers, forge) that every agent reads.

**Rule pack**: The rules for one technology area, such as Terraform or alerts, read only when a change touches it.
Rules for one Work repo belong in its Repo profile. _Avoid_: stack pack (its old name)
