# Software Factory

A kit that turns one agent session (Claude Code or Copilot), started in a repo, into an orchestrator. It moves each requested change through research, interview, spec, design, build, review, push and CI in one or more work repos, and stops for the human at each decision.

## Language

### Work

**Feature**:
The input for one change: text, a file, a Jira issue, a line of a Map's route or a finished spec.
_Avoid_: ticket, item, task

**Job**:
One run of one Feature through the loop, with an id such as `003-rate-limiting`.
_Avoid_: task, run, workflow

**Round**:
One review pass of one Job, numbered from 1.
_Avoid_: iteration, cycle

**Ticket**:
One vertical part of a Job that ships on its own in one work repo: its own branch, review rounds, pull request and merge.
_Avoid_: sub-task, story, child job

**Slice**:
One vertical, testable step inside a Ticket, with the files it changes and its check. It cuts through every layer it needs and is built as one commit.
_Avoid_: phase, step, layer

**Claim**:
The mark that a Feature has a Job, so that no second session starts the same work.
_Avoid_: lock

**Short path**:
The path of a small, clear Job: no Research and no Interview, and no Go when nothing is to be asked. The orchestrator offers it; the human accepts it.
_Avoid_: oneshot, tiny lane

**Path**:
The route a Job takes, set by the Interview's last questions: bug, prototype first, split into Tickets, or charted as a Map.
_Avoid_: lane, workflow

**End**:
Where a Job stops short of a merged change: research, design, prototype or Map.
_Avoid_: mode, job type

**Map**:
The plan for an input too big or too foggy for one Job: a destination, the decisions made, the open questions and, when none is left, the route of changes. It settles one question per session and builds nothing.
_Avoid_: roadmap, epic, backlog

**Stop**:
A point where the factory waits for the human: answers, Go, the next Slice, a push, or needs-human.
_Avoid_: pause, checkpoint

**One-way**:
A change that a revert does not undo. It is a Choice at Go and the last Slice.
_Avoid_: irreversible, breaking

### Roles

**Orchestrator**:
The agent session (Claude Code or Copilot) that runs `/factory`. It is the only writer of the board.
_Avoid_: controller, manager

**Designer**:
An agent that designs one option of a Contested design under one constraint, without seeing the other options.

**Reviewer**:
An agent that judges a Job's build from one point of view and gives one Verdict per Round.

**Lens**:
The one concern a Reviewer judges: code, security, observability or run. The run lens starts the service and tries each Slice's manual step; the builder never proves its own work.
_Avoid_: persona, perspective

**Lane**:
One step of the factory that follows a method written by another author (grilling, to-spec, tdd, code review, security, observability), copied into the Kit's references and credited in its third-party notices. The factory adds only its file contract and stops around it.
_Avoid_: persona, mode

**Verdict**:
A Reviewer's result for one Round: PASS or CHANGES.

**Choice**:
A question in a Job that only a human may settle: added scope, changed existing behaviour, an accepted risk, a One-way step, or a pick between real options.
_Avoid_: decision, open question

**Default**:
A spec item that follows the repo's conventions or the Research, and that needs no human.
_Avoid_: assumption

**Decision**:
The ready check's result for one Ticket after CI (`scripts/ready.py`): READY or ESCALATE. It can stop a Ticket; only the human merges it.

### Gates

**Contested**:
A design with a One-way item, a new module boundary or two shapes the Interview could not choose between, or one the human asks to see designed twice. Designers design it twice and the Spec gate attacks it.
_Avoid_: risky, complex

**Spec gate**:
The attack on a Contested design and its spec by a fresh agent, before Go. Its findings are advice.
_Avoid_: spec review (the term is ambiguous)

**Go**:
The human's approval of a Job's spec, which lets the build start.
_Avoid_: sign-off, approval (approval is the Decision)

**Interview**:
The orchestrator's questions to the human after Research and before the spec, about what the code cannot answer.
_Avoid_: grill, clarification

**Program design**:
The planned contracts, file tree, call tree and signatures of a Job, which the human approves at Go and the build must follow.
_Avoid_: technical design, low-level design

**Research**:
Facts about the Work repos' current code, gathered without knowledge of the Feature.
_Avoid_: analysis, discovery

**Conformance**:
Whether a Job's build meets its spec's acceptance criteria. The code Reviewer checks it.

### Places

**Kit**:
The factory itself (skills and agents), installed once per user.

**Home repo**:
The repo the session runs in. Its `.factory/` folder, kept out of git, holds the Repo profiles, the list of other repos and every Job's files.

**Work repo**:
A repo in which the factory builds a Ticket: the Home repo itself, or another repo a Job touches. Each Ticket gets a worktree and a pull request.
_Avoid_: target repo

**Repo profile**:
The facts about one Work repo (checks, MUSTs, layout, pointers, forge) that every agent reads.

**Stack pack**:
The shared rules for one technology area (such as Terraform or alerts), which an agent reads only when a change touches that area. Rules for a single Work repo belong in its Repo profile instead.

**Worktree**:
The separate checkout of one Ticket's branch, in which the builder and the Reviewers work.
